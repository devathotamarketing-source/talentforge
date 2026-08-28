import pytest
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import AsyncMock

from app.services import dependencies


@pytest.mark.asyncio
async def test_resolve_download_user_accepts_recent_grant(monkeypatch):
    assignment_id = uuid4()
    user_id = uuid4()
    request = SimpleNamespace(state=SimpleNamespace(), cookies=SimpleNamespace(get=lambda _k: None))
    candidate = SimpleNamespace(id=user_id, status="active")

    async def fake_grant(*, assignment_id):
        return str(user_id)

    monkeypatch.setattr(
        "app.services.auth_service.resolve_signed_pdf_download_grant",
        fake_grant,
    )
    monkeypatch.setattr(dependencies.user_repo, "get_user_by_id", AsyncMock(return_value=None))
    monkeypatch.setattr(
        dependencies.candidate_repo,
        "get_candidate_user_by_id",
        AsyncMock(return_value=candidate),
    )

    db = AsyncMock()
    result = await dependencies.resolve_download_user(
        db,
        request,
        assignment_id,
    )
    assert result is candidate
