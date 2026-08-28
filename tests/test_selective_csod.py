"""
Test script for selective CSOD push based on include_in_csod metadata flag.
Tests that sections with include_in_csod=False are excluded from CSOD HTML output.
"""
import pytest
from uuid import uuid4
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.mark.asyncio
async def test_csod_html_with_included_section(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that sections with include_in_csod=True appear in CSOD HTML output."""
    from app.services.csod_service import format_jd_to_html
    
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for CSOD HTML",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a section with include_in_csod=True
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "include_in_csod_section",
            "section_label": "Include in CSOD",
            "content": "This section should appear in CSOD HTML",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Get the JD to test format_jd_to_html
    jd_get_response = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    assert jd_get_response.status_code == 200
    jd_data = jd_get_response.json()
    
    # Format to HTML for CSOD
    html_output = format_jd_to_html(
        jd_data["content"],
        jd_data.get("custom_fields", {})
    )
    
    # Verify the section appears in HTML
    assert "Include in CSOD" in html_output or "include_in_csod_section" in html_output.lower()
    assert "This section should appear in CSOD HTML" in html_output


@pytest.mark.asyncio
async def test_csod_html_with_excluded_section(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that sections with include_in_csod=False are excluded from CSOD HTML output."""
    from app.services.csod_service import format_jd_to_html
    
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for CSOD Exclusion",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a section with include_in_csod=False
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "exclude_from_csod_section",
            "section_label": "Exclude from CSOD",
            "content": "This section should NOT appear in CSOD HTML",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": False
        },
        headers=auth_headers
    )
    
    # Add another section with include_in_csod=True for comparison
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "include_in_csod_section",
            "section_label": "Include in CSOD",
            "content": "This section should appear in CSOD HTML",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Get the JD to test format_jd_to_html
    jd_get_response = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    assert jd_get_response.status_code == 200
    jd_data = jd_get_response.json()
    
    # Format to HTML for CSOD
    html_output = format_jd_to_html(
        jd_data["content"],
        jd_data.get("custom_fields", {})
    )
    
    # Verify excluded section is not in HTML
    assert "Exclude from CSOD" not in html_output
    assert "This section should NOT appear in CSOD HTML" not in html_output
    
    # Verify included section is in HTML
    assert "Include in CSOD" in html_output
    assert "This section should appear in CSOD HTML" in html_output


@pytest.mark.asyncio
async def test_csod_html_standard_sections_respect_metadata(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that standard sections (summary, key_duties, etc.) respect include_in_csod metadata."""
    from app.services.csod_service import format_jd_to_html
    
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Standard CSOD Sections",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description with summary and duties"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Update metadata for summary to exclude from CSOD
    await client.patch(
        f"/job_descriptions/{jd_id}/sections/summary/metadata",
        json={"include_in_csod": False},
        headers=auth_headers
    )
    
    # Get the JD to test format_jd_to_html
    jd_get_response = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    assert jd_get_response.status_code == 200
    jd_data = jd_get_response.json()
    
    # Format to HTML for CSOD
    html_output = format_jd_to_html(
        jd_data["content"],
        jd_data.get("custom_fields", {})
    )
    
    # The summary should be excluded from HTML
    # Note: This depends on the actual content, but the metadata system should work
    assert "SUMMARY" not in html_output.upper()


@pytest.mark.asyncio
async def test_csod_html_with_weighted_points_section(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that weighted points sections with include_in_csod=True appear correctly in HTML."""
    from app.services.csod_service import format_jd_to_html
    
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Weighted CSOD",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a weighted points section with include_in_csod=True
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "weighted_csod_section",
            "section_label": "Weighted Skills",
            "content": [
                {"point": "Python", "weight": 40},
                {"point": "JavaScript", "weight": 30},
                {"point": "SQL", "weight": 30}
            ],
            "section_type": "points",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Get the JD to test format_jd_to_html
    jd_get_response = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    assert jd_get_response.status_code == 200
    jd_data = jd_get_response.json()
    
    # Format to HTML for CSOD
    html_output = format_jd_to_html(
        jd_data["content"],
        jd_data.get("custom_fields", {})
    )
    
    # Verify the weighted section appears in HTML with weights
    assert "Weighted Skills" in html_output
    assert "Python" in html_output
    assert "40%" in html_output
    assert "JavaScript" in html_output
    assert "30%" in html_output


@pytest.mark.asyncio
async def test_csod_html_weighted_points_excluded(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that weighted points sections with include_in_csod=False are excluded from HTML."""
    from app.services.csod_service import format_jd_to_html
    
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Excluded Weighted CSOD",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a weighted points section with include_in_csod=False
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "excluded_weighted_section",
            "section_label": "Excluded Skills",
            "content": [
                {"point": "Python", "weight": 40},
                {"point": "JavaScript", "weight": 30},
                {"point": "SQL", "weight": 30}
            ],
            "section_type": "points",
            "include_in_pdf": True,
            "include_in_csod": False
        },
        headers=auth_headers
    )
    
    # Get the JD to test format_jd_to_html
    jd_get_response = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    assert jd_get_response.status_code == 200
    jd_data = jd_get_response.json()
    
    # Format to HTML for CSOD
    html_output = format_jd_to_html(
        jd_data["content"],
        jd_data.get("custom_fields", {})
    )
    
    # Verify the weighted section is excluded from HTML
    assert "Excluded Skills" not in html_output
    assert "Python" not in html_output


@pytest.mark.asyncio
async def test_toggle_include_in_csod(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test toggling include_in_csod flag and verifying HTML output changes."""
    from app.services.csod_service import format_jd_to_html
    
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Toggle CSOD",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a section with include_in_csod=True
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "toggle_csod_section",
            "section_label": "Toggle CSOD Section",
            "content": "This section can be toggled for CSOD",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Get the JD
    jd_get_response = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    jd_data = jd_get_response.json()
    
    # Format to HTML - section should be included
    html_output1 = format_jd_to_html(
        jd_data["content"],
        jd_data.get("custom_fields", {})
    )
    assert "Toggle CSOD Section" in html_output1
    
    # Toggle include_in_csod to False
    await client.patch(
        f"/job_descriptions/{jd_id}/sections/toggle_csod_section/metadata",
        json={"include_in_csod": False},
        headers=auth_headers
    )
    
    # Get updated JD
    jd_get_response2 = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    jd_data2 = jd_get_response2.json()
    
    # Format to HTML - section should now be excluded
    html_output2 = format_jd_to_html(
        jd_data2["content"],
        jd_data2.get("custom_fields", {})
    )
    assert "Toggle CSOD Section" not in html_output2
    
    # Toggle back to True
    await client.patch(
        f"/job_descriptions/{jd_id}/sections/toggle_csod_section/metadata",
        json={"include_in_csod": True},
        headers=auth_headers
    )
    
    # Get updated JD
    jd_get_response3 = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    jd_data3 = jd_get_response3.json()
    
    # Format to HTML - section should be included again
    html_output3 = format_jd_to_html(
        jd_data3["content"],
        jd_data3.get("custom_fields", {})
    )
    assert "Toggle CSOD Section" in html_output3


@pytest.mark.asyncio
async def test_csod_html_multiple_sections_mixed_flags(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test CSOD HTML with multiple sections having mixed include_in_csod flags."""
    from app.services.csod_service import format_jd_to_html
    
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Mixed CSOD Flags",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add multiple sections with different flags
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "include_section_1",
            "section_label": "Include Section 1",
            "content": "Content 1",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "exclude_section_1",
            "section_label": "Exclude Section 1",
            "content": "Content 2",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": False
        },
        headers=auth_headers
    )
    
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "include_section_2",
            "section_label": "Include Section 2",
            "content": "Content 3",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Get the JD
    jd_get_response = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    jd_data = jd_get_response.json()
    
    # Format to HTML for CSOD
    html_output = format_jd_to_html(
        jd_data["content"],
        jd_data.get("custom_fields", {})
    )
    
    # Verify included sections are present
    assert "Include Section 1" in html_output
    assert "Include Section 2" in html_output
    
    # Verify excluded section is not present
    assert "Exclude Section 1" not in html_output


@pytest.mark.asyncio
async def test_csod_html_character_limit_with_filtered_sections(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that CSOD HTML character limit is respected when sections are filtered."""
    from app.services.csod_service import format_jd_to_html
    
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for CSOD Character Limit",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a large section that would exceed limit if included
    large_content = "This is a very long section. " * 500  # ~10,000 characters
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "large_section",
            "section_label": "Large Section",
            "content": large_content,
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": False  # Exclude from CSOD
        },
        headers=auth_headers
    )
    
    # Add a small section that should be included
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "small_section",
            "section_label": "Small Section",
            "content": "This is a small section.",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Get the JD
    jd_get_response = await client.get(
        f"/job_descriptions/{jd_id}",
        headers=auth_headers
    )
    jd_data = jd_get_response.json()
    
    # Format to HTML for CSOD
    html_output = format_jd_to_html(
        jd_data["content"],
        jd_data.get("custom_fields", {}),
        max_chars=3990
    )
    
    # Verify the large section is excluded
    assert "Large Section" not in html_output
    
    # Verify the small section is included
    assert "Small Section" in html_output
    
    # Verify total length is within limit
    assert len(html_output) <= 3990
