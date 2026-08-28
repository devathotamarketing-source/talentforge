from app.schemas.schemas import LoginResponse


def test_login_response_defaults_to_mfa_false():
    response = LoginResponse(access_token="token", role="Admin")

    assert response.mfa is False


def test_login_response_uses_candidate_mfa_state():
    response = LoginResponse(access_token="token", role="User", mfa=True)

    assert response.mfa is True
