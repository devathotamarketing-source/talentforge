from app.services.auth_service import should_require_mfa_for_role


class DummyUser:
    def __init__(self, role="User", mfa_required=False, mfa_enabled=False, mfa_verified=False):
        self.role = role
        self.mfa_required = mfa_required
        self.mfa_enabled = mfa_enabled
        self.mfa_verified = mfa_verified


def test_required_role_is_enforced_by_policy():
    user = DummyUser(role="Manager")
    assert should_require_mfa_for_role(user, {"required_roles": ["Manager"]}) is True


def test_optional_role_is_not_enforced_by_policy():
    user = DummyUser(role="HR")
    assert should_require_mfa_for_role(user, {"optional_roles": ["HR"]}) is False


def test_user_mfa_flag_still_enforces_when_no_policy_is_set():
    user = DummyUser(role="User", mfa_required=True)
    assert should_require_mfa_for_role(user, {}) is True
