import sys
import os
from uuid import uuid4

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Mock enough of the JobDescription model to test the utility
class JobDescription:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

# Mock flag_modified to avoid SQLAlchemy dependency issues in standalone test
import app.repository.jd_repository
app.repository.jd_repository.flag_modified = lambda obj, attr: print(f"Flagged {attr} as modified")

from app.repository.jd_repository import _clean_jd_watermarks

def test_cleaning():
    jd = JobDescription(
        title="[[mod:#7FFF00:ramaiah:2026-05-04T15:54:25.667Z]]Software Engineer[[/mod]]",
        company_name="[[mod:1]]Acme Corp[[/mod]]",
        content={
            "summary": "[[mod:xxx]]This is a summary[[/mod]]",
            "key_duties": [
                {"point": "[[mod:yyy]]Duty 1[[/mod]]", "weight": 50},
                {"point": "Duty 2", "weight": 50}
            ],
            "essential_duties_and_responsibilities": "[[mod:zzz]]More duties[[/mod]] and some [[mod:abc]]extra content[[/mod]]"
        },
        input_prompt="Title: [[mod:...] Software Engineer"
    )
    
    print("Before cleaning:")
    print(f"Title: {jd.title}")
    print(f"Content: {jd.content}")
    
    _clean_jd_watermarks(jd)
    
    print("\nAfter cleaning:")
    print(f"Title: {jd.title}")
    print(f"Content: {jd.content}")
    
    assert jd.title == "Software Engineer"
    assert jd.company_name == "Acme Corp"
    assert jd.content["summary"] == "This is a summary"
    assert jd.content["key_duties"][0]["point"] == "Duty 1"
    assert jd.content["key_duties"][1]["point"] == "Duty 2"
    assert jd.content["essential_duties_and_responsibilities"] == "More duties and some extra content"
    
    print("\nTest passed!")

def test_template_excel_parsers():
    from app.routers.template_routes import _parse_list_column, _parse_weighted_column
    
    # 1. Test list parsing
    assert _parse_list_column(None) == []
    assert _parse_list_column("A, B, C") == ["A", "B", "C"]
    assert _parse_list_column("A\nB\nC") == ["A", "B", "C"]
    assert _parse_list_column('["A", "B"]') == ["A", "B"]
    
    # 2. Test weighted column parsing - Empty
    assert _parse_weighted_column(None) == []
    
    # 3. Test weighted column parsing - Missing weights (equal distribution to 100%)
    res = _parse_weighted_column("• Duty 1\n- Duty 2\n* Duty 3")
    assert len(res) == 3
    assert res[0]["point"] == "Duty 1"
    assert res[1]["point"] == "Duty 2"
    assert res[2]["point"] == "Duty 3"
    assert sum(item["weight"] for item in res) == 100
    assert res[0]["weight"] == 34
    assert res[1]["weight"] == 33
    assert res[2]["weight"] == 33
    
    # 4. Test weighted column parsing - Comma/semi-colon split
    res_semi = _parse_weighted_column("Duty A; Duty B")
    assert len(res_semi) == 2
    assert res_semi[0]["point"] == "Duty A"
    assert res_semi[0]["weight"] == 50
    assert res_semi[1]["weight"] == 50
    
    # 5. Test weighted column parsing - JSON representation
    json_val = '[{"point": "• Python Dev", "weight": 40}, {"point": "React", "weight": 30}]'
    res_json = _parse_weighted_column(json_val)
    assert len(res_json) == 2
    assert res_json[0]["point"] == "Python Dev"
    # Scales 40 + 30 = 70 to 100
    assert sum(item["weight"] for item in res_json) == 100
    
    # 6. Test weighted column parsing - Single JSON object or invalid json parsing fallback
    res_single = _parse_weighted_column('{"point": "Lead", "weight": 100}')
    assert len(res_single) == 1
    assert res_single[0]["point"] == "Lead"
    assert res_single[0]["weight"] == 100

    # 7. Test user's exact case (nested JSON with apostrophes)
    user_qual_req = [
        {
            "point": '[{"point":"Bachelor\'s degree in Computer Science or related discipline", "weight": 26}, {"point":"Experience with enterprise governance frameworks", "weight": 12}]',
            "weight": 13
        }
    ]
    res_user = _parse_weighted_column(user_qual_req)
    assert len(res_user) == 2
    assert res_user[0]["point"] == "Bachelor's degree in Computer Science or related discipline"
    assert res_user[1]["point"] == "Experience with enterprise governance frameworks"
    assert sum(item["weight"] for item in res_user) == 100

    # 8. Test list column parsing of stringified JSON/dicts (e.g. tools_technologies)
    user_tools = [
        "{'point': 'Python, SQL, Tableau, Power BI', 'weight': 47}",
        "{'point': 'Docker, Kubernetes, Terraform, Jenkins', 'weight': 35}",
        "{'point': 'Node.js, Express.js, PostgreSQL, Redis', 'weight': 18}"
    ]
    res_tools = _parse_list_column(user_tools)
    assert res_tools == [
        "Python, SQL, Tableau, Power BI",
        "Docker, Kubernetes, Terraform, Jenkins",
        "Node.js, Express.js, PostgreSQL, Redis"
    ]

    print("\nTemplate excel parser tests passed!")

if __name__ == "__main__":
    try:
        test_cleaning()
        test_template_excel_parsers()
    except Exception as e:
        print(f"\nTest failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
