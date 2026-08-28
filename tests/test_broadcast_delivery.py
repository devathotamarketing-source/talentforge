from datetime import datetime, timezone
from uuid import uuid4
from unittest.mock import AsyncMock, patch

import pytest

from app.models.models import BroadcastMessage
from app.services.notification_service import (
    build_broadcast_ws_message,
    build_shutdown_ws_message,
    manager,
    push_platform_broadcast_update,
)


def _broadcast(*, broadcast_type: str = "shutdown", is_active: bool = True) -> BroadcastMessage:
    now = datetime.now(timezone.utc)
    return BroadcastMessage(
        id=uuid4(),
        title="Planned maintenance",
        message="The platform will shut down shortly.",
        type=broadcast_type,
        is_active=is_active,
        expires_at=None,
        created_at=now,
        updated_at=now,
        created_by_id=None,
    )


def test_build_shutdown_ws_message_for_active_shutdown():
    item = _broadcast()
    payload = build_shutdown_ws_message(action="created", broadcast=item, broadcasts=[item])
    assert payload is not None
    assert payload["type"] == "shutdown"
    assert payload["active"] is True
    assert payload["broadcasts"][0]["type"] == "shutdown"


def test_build_shutdown_ws_message_ignored_for_info_broadcast():
    item = _broadcast(broadcast_type="info")
    payload = build_shutdown_ws_message(action="created", broadcast=item, broadcasts=[item])
    assert payload is None


@pytest.mark.asyncio
async def test_push_platform_broadcast_update_sends_shutdown_message():
    item = _broadcast()
    manager.broadcast_to_all = AsyncMock()
    await push_platform_broadcast_update(action="created", broadcast=item, active_broadcasts=[item])
    assert manager.broadcast_to_all.await_count == 2
    first_call = manager.broadcast_to_all.await_args_list[0].args[0]
    second_call = manager.broadcast_to_all.await_args_list[1].args[0]
    assert first_call["type"] == "broadcast"
    assert second_call["type"] == "shutdown"
    assert second_call["active"] is True


def test_build_broadcast_ws_message_includes_active_list():
    item = _broadcast(broadcast_type="warning")
    payload = build_broadcast_ws_message(action="sync", broadcasts=[item])
    assert payload["type"] == "broadcast"
    assert payload["action"] == "sync"
    assert len(payload["broadcasts"]) == 1
