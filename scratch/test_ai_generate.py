import asyncio
from app.services.enhanced_ai_service import generate_job_description

async def main():
    data = {
        "title": "Senior Software Engineer",
        "company_name": "Phenomecloud",
        "job_id": "JD-101",
        "job_family": "Engineering",
        "job_level": "L3",
        "department": "Engineering",
        "location": "Remote",
        "city": "Remote",
        "country_code": "US",
        "seniority": "Senior",
        "employment_type": "Full-Time",
        "industry": "Technology",
        "salary_range": "$120,000 - $150,000",
        "salary_symbol": "$",
        "salary_min_value": "120000",
        "salary_max_value": "150000",
        "salary_period": "Year",
        "key_skills_and_requirements": "Python, FastAPI, PostgreSQL",
        "core_competencies": "",
        "functional_competencies": "",
        "additional_context": "Create a backend engineer job description",
        "model_name": "phenomecloud-small"
    }

    try:
        print("Calling generate_job_description...")
        result = await generate_job_description(data)
        print("Success! Result keys:", result.keys())
    except Exception as e:
        import traceback
        print("Error during generation:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
