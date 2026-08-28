"""Reproduce my-tasks locally without putting tokens on the command line."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from uuid import UUID

from httpx import ASGITransport, AsyncClient

from app.main import app
from app.services.dependencies import get_current_candidate

CANDIDATE_ID = UUID("67d38efc-c64a-4d29-9b77-5b1fff925320")


def _fake_candidate():
    return SimpleNamespace(
        id=CANDIDATE_ID,
        email="test@example.com",
        full_name="Test Candidate",
        digital_signature_url=None,
        org_id=CANDIDATE_ID,
        role="User",
        status="active",
    )


async def main() -> None:
    app.dependency_overrides[get_current_candidate] = _fake_candidate
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            with patch(
                "app.services.candidate_user_service.candidate_repo.list_jd_assignments_by_candidate",
                new=AsyncMock(return_value=[]),
            ):
                r = await client.get("/candidate-users/my-tasks?status=completed")
                print("mocked empty:", r.status_code, r.text)

            r2 = await client.get("/candidate-users/my-tasks?status=completed")
            print("real db:", r2.status_code, r2.text[:500])
    finally:
        app.dependency_overrides.clear()


if __name__ == "__main__":
    asyncio.run(main())
