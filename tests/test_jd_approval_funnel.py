import uuid

import pytest

import app.services.analytics_service as analytics_service_module
from app.services.analytics_service import AnalyticsService


@pytest.mark.asyncio
async def test_get_jd_approval_funnel_returns_funnel_data(monkeypatch):
    service = AnalyticsService()
    target_org_id = uuid.uuid4()
    expected = {
        "total_intake": 217,
        "manager_review": 191,
        "hr_review": 148,
        "accepted": 91,
        "rejected": 48,
        "rate": 42,
    }

    async def fake_get_jd_approval_funnel(db, org_id):
        assert org_id == target_org_id
        return expected

    monkeypatch.setattr(
        analytics_service_module.analytics_repository,
        "get_jd_approval_funnel",
        fake_get_jd_approval_funnel,
    )

    result = await service.get_jd_approval_funnel(
        db=object(),
        org_id=target_org_id,
    )

    assert result == expected
    assert result["total_intake"] == 217
    assert result["rate"] == 42
