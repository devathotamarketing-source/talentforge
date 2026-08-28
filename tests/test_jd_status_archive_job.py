import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.schemas.schemas import JDBulkStatusUpdateRequest, JDStatusUpdateRequest, JobDescriptionResponse


def test_single_status_update_accepts_archive_job():
    payload = JDStatusUpdateRequest(status="archive_job")

    assert payload.status == "archive_job"


def test_bulk_status_update_accepts_archive_job_target():
    payload = JDBulkStatusUpdateRequest(
        from_status="draft",
        to_status="archive_job",
        jd_ids=[uuid4()],
    )

    assert payload.to_status == "archive_job"


def test_job_description_response_coerces_empty_list_custom_fields_to_dict():
    jd = SimpleNamespace(
        id=uuid4(),
        org_id=None,
        creator_id=None,
        creator_name=None,
        template_id=None,
        title="Sample JD",
        company_name=None,
        job_id=None,
        job_family=None,
        job_level=None,
        department=None,
        location=None,
        city=None,
        country_code="US",
        seniority=None,
        industry="Technology",
        salary_range=None,
        salary_symbol=None,
        salary_min_value=None,
        salary_max_value=None,
        salary_period=None,
        employment_type=None,
        key_skills=None,
        core_competencies=None,
        functional_competencies=None,
        additional_context=None,
        image_url=None,
        content={},
        custom_fields=[],
        eeoc_flags=[],
        eeoc_cleared=False,
        status="draft",
        public_jd_id=None,
        word_count=None,
        generation_mode=None,
        finalized_at=None,
        parent_jd_id=None,
        is_main=True,
        version_history=[],
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    response = JobDescriptionResponse.model_validate(jd)

    assert response.custom_fields == {}
