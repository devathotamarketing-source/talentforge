from types import SimpleNamespace
from uuid import uuid4

import pytest
from unittest.mock import AsyncMock

import jose.jwt as jose_jwt
import app.routers.auth_routes as auth_routes
from app.schemas.schemas import LoginMFAVerifyRequest


@pytest.mark.asyncio
async def test_verify_login_mfa_stores_session_in_redis(monkeypatch):
    user = SimpleNamespace(
        id=uuid4(),
        role="Admin",
        full_name="Test User",
        email="test@example.com",
        region="US",
        color_code=None,
        org_id=None,
        mfa_secret="encrypted",
    )

    db = AsyncMock()

    monkeypatch.setattr(auth_routes.user_repo, "get_user_by_id", AsyncMock(return_value=user))
    monkeypatch.setattr(auth_routes.auth_repo, "create_user_session", AsyncMock())
    monkeypatch.setattr(auth_routes, "read_secret", lambda _: "shared-secret")
    monkeypatch.setattr(jose_jwt, "decode", lambda *args, **kwargs: {"sub": str(user.id), "type": "mfa"})
    monkeypatch.setattr(auth_routes, "verify_totp_code", lambda *args, **kwargs: True)
    monkeypatch.setattr(auth_routes, "create_access_token", lambda data: "fake-token")
    monkeypatch.setattr(auth_routes, "get_client_ip", lambda request: "203.0.113.10")

    set_session_id = AsyncMock()
    store_token = AsyncMock()
    monkeypatch.setattr(auth_routes.redis_service, "set_session_id", set_session_id)
    monkeypatch.setattr(auth_routes.redis_service, "store_token", store_token)

    class DummyRequest:
        headers = {"User-Agent": "pytest"}

    response = await auth_routes.verify_login_mfa(
        LoginMFAVerifyRequest(temp_token="dummy-token", otp="123456"),
        DummyRequest(),
        db=db,
    )

    assert response.access_token == "fake-token"
    set_session_id.assert_awaited_once()
    store_token.assert_awaited_once()
