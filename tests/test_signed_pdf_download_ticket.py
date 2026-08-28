import pytest
from uuid import uuid4

from app.services.auth_service import (
    issue_signed_pdf_download_ticket,
    resolve_signed_pdf_download_ticket,
)
from app.services.redis_service import redis_service


@pytest.mark.asyncio
async def test_signed_pdf_download_ticket_issue_and_consume():
    assignment_id = uuid4()
    user_id = uuid4()

    ticket = await issue_signed_pdf_download_ticket(assignment_id=assignment_id, user_id=user_id)
    assert ticket

    resolved_user_id = await resolve_signed_pdf_download_ticket(ticket=ticket, assignment_id=assignment_id)
    assert resolved_user_id == str(user_id)

    # Tickets remain valid until expiry (supports retry / re-export).
    assert await resolve_signed_pdf_download_ticket(ticket=ticket, assignment_id=assignment_id) == str(user_id)


@pytest.mark.asyncio
async def test_signed_pdf_download_ticket_rejects_wrong_assignment():
    assignment_id = uuid4()
    other_assignment_id = uuid4()
    user_id = uuid4()

    ticket = await issue_signed_pdf_download_ticket(assignment_id=assignment_id, user_id=user_id)
    assert await resolve_signed_pdf_download_ticket(ticket=ticket, assignment_id=other_assignment_id) is None
