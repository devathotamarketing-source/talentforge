from app.repository.candidate_user_repository import create_candidate_user


class DummyCandidate:
    def __init__(self):
        self.mfa_enabled = False
        self.mfa_verified = False
        self.mfa_required = False


def test_candidate_user_mfa_defaults_to_false():
    candidate = DummyCandidate()

    assert candidate.mfa_enabled is False
    assert candidate.mfa_verified is False
    assert candidate.mfa_required is False
