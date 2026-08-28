import string

from app.services.mfa_service import generate_mfa_secret, generate_totp_code, verify_totp_code


def test_generate_mfa_secret_returns_base32_string():
    secret = generate_mfa_secret()

    assert secret
    assert len(secret) >= 16
    assert all(ch in string.ascii_uppercase + string.digits for ch in secret)


def test_verify_totp_code_accepts_matching_generated_code():
    secret = generate_mfa_secret()
    current_time = 1710000000
    code = generate_totp_code(secret, current_time=current_time)

    assert verify_totp_code(secret, code, current_time=current_time)
