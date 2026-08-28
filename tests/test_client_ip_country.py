from types import SimpleNamespace

import pytest

from app.core import client_ip
from app.core.client_ip import normalize_country_value


def test_normalize_country_value_ignores_placeholder_string():
    assert normalize_country_value("string") is None
    assert normalize_country_value("  string  ") is None
    assert normalize_country_value(None) is None
    assert normalize_country_value("US") == "US"
    assert normalize_country_value("India") == "India"


@pytest.mark.asyncio
async def test_get_client_ip_and_country_uses_header_fallback(monkeypatch):
    class DummyRequest:
        def __init__(self):
            self.client = SimpleNamespace(host="203.0.113.10")
            self.headers = {
                "CF-IPCountry": "US",
                "X-Forwarded-For": "198.51.100.42",
            }

    async def fake_country_from_api(ip):
        return None

    monkeypatch.setattr(client_ip, "_country_from_api", fake_country_from_api)
    monkeypatch.setattr(client_ip.settings, "trusted_proxy_ips", "203.0.113.10")

    request = DummyRequest()
    ip, country = await client_ip.get_client_ip_and_country(request)

    assert ip == "198.51.100.42"
    assert country == "US"


@pytest.mark.asyncio
async def test_get_client_ip_and_country_uses_public_ip_fallback_for_private_request(monkeypatch):
    class DummyRequest:
        def __init__(self):
            self.client = SimpleNamespace(host="127.0.0.1")
            self.headers = {}

    async def fake_country_from_api(ip):
        assert ip is None
        return "IN"

    monkeypatch.setattr(client_ip, "_country_from_api", fake_country_from_api)

    request = DummyRequest()
    ip, country = await client_ip.get_client_ip_and_country(request)

    assert ip == "127.0.0.1"
    assert country == "IN"


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://example.com/logo.png", True),
        ("http://127.0.0.1/logo.png", False),
        ("http://localhost/logo.png", False),
        ("http://169.254.169.254/latest/meta-data", False),
        ("ftp://example.com/x", False),
    ],
)
def test_is_safe_external_url(url: str, expected: bool):
    from app.core.http_client import is_safe_external_url

    assert is_safe_external_url(url) is expected


@pytest.mark.asyncio
async def test_health_check_db_returns_tuple():
    from app.core.database import health_check_db

    ok, message = await health_check_db()
    assert isinstance(ok, bool)
    assert isinstance(message, str)


def test_validate_password_minimum_length():
    from app.schemas.validators import validate_password_strength

    with pytest.raises(ValueError, match="8"):
        validate_password_strength("Short1!")
    assert validate_password_strength("ValidPass123!") == "ValidPass123!"


def test_super_admin_sql_guardrails():
    from app.services.super_admin_agent_service import SuperAdminAgentService

    svc = SuperAdminAgentService()
    assert svc._validate_sql_safety("SELECT 1") is True
    assert svc._validate_sql_safety("DROP TABLE users") is False
    assert svc._validate_sql_safety("SELECT 1; DROP TABLE users") is False
    assert svc._validate_sql_safety("SELECT pg_sleep(10)") is False
    limited = svc._enforce_row_limit("SELECT * FROM users")
    assert "LIMIT" in limited.upper()
