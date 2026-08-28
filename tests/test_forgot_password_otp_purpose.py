from types import SimpleNamespace

import pytest

from app.routers import auth_routes
from app.schemas.schemas import ForgotPasswordInitiateRequest, OTPVerification


@pytest.mark.asyncio
async def test_initiate_forgot_password_accepts_purpose(monkeypatch):
    user = SimpleNamespace(full_name="Jane Doe")

    async def fake_get_user_by_email(db, email):
        assert email == "user@example.com"
        return user

    async def fake_send_password_reset_otp(db, email, display_name, purpose=None):
        assert email == "user@example.com"
        assert display_name == "Jane Doe"
        assert purpose == "mfa"
        return True, "sent"

    monkeypatch.setattr(auth_routes.user_repo, "get_user_by_email", fake_get_user_by_email)
    monkeypatch.setattr(auth_routes.otp_service, "send_password_reset_otp", fake_send_password_reset_otp)

    response = await auth_routes.initiate_forgot_password(
        request=None,
        payload=ForgotPasswordInitiateRequest(email="user@example.com", purpose="mfa"),
        db=object(),
    )

    assert response["message"] == "MFA verification code sent to your email. It expires in 5 minutes."


@pytest.mark.asyncio
async def test_verify_forgot_password_otp_accepts_purpose(monkeypatch):
    async def fake_verify_otp(db, email, otp_code, purpose=None):
        assert email == "user@example.com"
        assert otp_code == "123456"
        assert purpose == "mfa"
        return True, "ok"

    monkeypatch.setattr(auth_routes.otp_service, "verify_otp", fake_verify_otp)

    response = await auth_routes.verify_forgot_password_otp(
        request=None,
        verification_req=OTPVerification(email="user@example.com", otp_code="123456", purpose="mfa"),
        db=object(),
    )

    assert response.verified is True
    assert response.message == "OTP verified successfully."
