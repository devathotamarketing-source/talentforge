import pytest
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import AsyncMock

from app.services import dependencies


@pytest.mark.asyncio
async def test_resolve_download_user_accepts_ticket(monkeypatch):
    assignment_id = uuid4()
    user_id = uuid4()
    request = SimpleNamespace(state=SimpleNamespace())
    candidate = SimpleNamespace(id=user_id, status="active")

    async def fake_resolve(*, ticket, assignment_id):
        assert ticket == "test-ticket"
        return str(user_id)

    monkeypatch.setattr(
        "app.services.auth_service.resolve_signed_pdf_download_ticket",
        fake_resolve,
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
        ticket="test-ticket",
    )
    assert result is candidate
