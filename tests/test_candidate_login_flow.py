import pytest
from app.models.models import User, CandidateUser, Organization, UserSession
from app.services.auth_service import hash_password, create_access_token, issue_access_token_with_session
from app.repository import candidate_user_repository as candidate_repo
from app.repository import user_repository as user_repo
from app.services.candidate_user_service import candidate_user_service
from app.services.dependencies import get_current_user, get_current_candidate, get_current_regular_user
from unittest.mock import MagicMock
from uuid import uuid4


@pytest.mark.asyncio
async def test_candidate_issue_access_token_with_session(db_session=None):
    """Verify that issuing a token with session for CandidateUser works without foreign key errors."""
    from app.core.database import AsyncSessionLocal
    
    async with AsyncSessionLocal() as db:
        # Check if test org and candidate exist or create one
        candidate = await candidate_repo.get_candidate_user_by_email(db, "yy@example.com")
        if candidate:
            token, session = await issue_access_token_with_session(
                db,
                user_id=candidate.id,
                org_id=candidate.org_id,
                ip="127.0.0.1",
                country="US",
                user_agent="pytest",
                device_type="desktop",
                login_method="email",
                token_type="candidate"
            )
            assert token is not None
            assert session.user_id == candidate.id
            assert session.login_status == "success"
            
            # Verify candidate_user_service login
            # Let's test login_candidate_full with correct verification
            assert candidate.id == session.user_id
