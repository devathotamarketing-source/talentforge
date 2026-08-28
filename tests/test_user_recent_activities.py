import uuid

import pytest

import app.services.analytics_service as analytics_service_module
from app.services.analytics_service import AnalyticsService


@pytest.mark.asyncio
async def test_get_user_recent_activities_returns_repository_events(monkeypatch):
    service = AnalyticsService()
    target_user_id = uuid.uuid4()
    target_org_id = uuid.uuid4()
    expected = [
        {
            "id": "activity-1",
            "type": "jd_created",
            "title": "Created JD",
            "created_at": "2024-01-01T00:00:00Z",
        }
    ]

    async def fake_get_recent_user_activities(db, *, user_id, org_id=None, limit=20):
        assert user_id == target_user_id
        assert org_id == target_org_id
        assert limit == 3
        return expected

    monkeypatch.setattr(
        analytics_service_module.analytics_repository,
        "get_recent_user_activities",
        fake_get_recent_user_activities,
    )

    result = await service.get_user_recent_activities(
        db=object(),
        user_id=target_user_id,
        org_id=target_org_id,
        limit=3,
    )

    assert result == expected
