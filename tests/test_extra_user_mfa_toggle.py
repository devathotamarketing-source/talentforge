from types import SimpleNamespace

import pytest

from app.routers import extra_routes
from app.schemas.schemas import OrgUserMfaToggleRequest


@pytest.mark.asyncio
async def test_toggle_user_mfa_by_email_updates_target_user(monkeypatch):
    current_user = SimpleNamespace(role="Admin", org_id="org-1", id="admin-1")
    target_user = SimpleNamespace(
        id="user-1",
        email="user@example.com",
        org_id="org-1",
        mfa_enabled=False,
        mfa_verified=False,
        mfa_secret=None,
        backup_codes=None,
    )

    async def fake_get_user_by_email(db, email):
        assert email == "user@example.com"
        return target_user

    async def fake_update_user_mfa_state(db, user, **kwargs):
        assert user is target_user
        assert kwargs == {"enabled": True, "verified": False}
        user.mfa_enabled = True
        user.mfa_verified = False
        return user

    monkeypatch.setattr(extra_routes.user_repo, "get_user_by_email", fake_get_user_by_email)
    monkeypatch.setattr(extra_routes.user_repo, "update_user_mfa_state", fake_update_user_mfa_state)

    response = await extra_routes.toggle_user_mfa_by_email(
        payload=OrgUserMfaToggleRequest(email="USER@example.com", mfa=True),
        db=object(),
        current_user=current_user,
    )

    assert response == {
        "email": "user@example.com",
        "id": "user-1",
        "mfa": True,
        "org_id": "org-1",
    }


@pytest.mark.asyncio
async def test_toggle_user_mfa_by_email_updates_candidate_user(monkeypatch):
    current_user = SimpleNamespace(role="Admin", org_id="org-1", id="admin-1")
    target_candidate = SimpleNamespace(
        id="candidate-1",
        email="candidate@example.com",
        org_id="org-1",
        mfa_enabled=False,
        mfa_verified=False,
        mfa_required=False,
    )

    async def fake_get_user_by_email(db, email):
        assert email == "candidate@example.com"
        return None

    async def fake_get_candidate_user_by_email(db, email, org_id=None):
        assert email == "candidate@example.com"
        return target_candidate

    async def fake_update_candidate_mfa_state(db, candidate, **kwargs):
        assert candidate is target_candidate
        assert kwargs == {"enabled": True, "verified": False}
        candidate.mfa_enabled = True
        candidate.mfa_verified = False
        return candidate

    monkeypatch.setattr(extra_routes.user_repo, "get_user_by_email", fake_get_user_by_email)
    monkeypatch.setattr(extra_routes.candidate_repo, "get_candidate_user_by_email", fake_get_candidate_user_by_email)
    monkeypatch.setattr(extra_routes.candidate_repo, "update_candidate_mfa_state", fake_update_candidate_mfa_state)

    response = await extra_routes.toggle_user_mfa_by_email(
        payload=OrgUserMfaToggleRequest(email="CANDIDATE@example.com", mfa=True),
        db=object(),
        current_user=current_user,
    )

    assert response == {
        "email": "candidate@example.com",
        "id": "candidate-1",
        "mfa": True,
        "org_id": "org-1",
    }
