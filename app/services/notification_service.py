import asyncio
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Set
from uuid import UUID
from fastapi import WebSocket
from sqlalchemy.ext.asyncio import AsyncSession
from app.repository import notification_repository as notify_repo
from app.core.logging import get_logger
from app.models.models import BroadcastMessage, Notification

logger = get_logger()


def serialize_broadcast_message(broadcast: BroadcastMessage) -> dict:
    return {
        "id": str(broadcast.id),
        "title": broadcast.title,
        "message": broadcast.message,
        "type": broadcast.type,
        "is_active": broadcast.is_active,
        "expires_at": broadcast.expires_at.isoformat() if broadcast.expires_at else None,
        "created_at": broadcast.created_at.isoformat() if broadcast.created_at else None,
        "updated_at": broadcast.updated_at.isoformat() if broadcast.updated_at else None,
        "created_by_id": str(broadcast.created_by_id) if broadcast.created_by_id else None,
    }


def build_broadcast_ws_message(
    *,
    action: str,
    broadcast: BroadcastMessage | None = None,
    broadcasts: list[BroadcastMessage] | None = None,
) -> dict:
    serialized = [serialize_broadcast_message(item) for item in broadcasts] if broadcasts is not None else None
    single = serialize_broadcast_message(broadcast) if broadcast is not None else None
    return {
        "type": "broadcast",
        "action": action,
        "broadcast": single,
        "broadcasts": serialized if serialized is not None else ([single] if single else []),
    }


def build_shutdown_ws_message(
    *,
    action: str,
    broadcast: BroadcastMessage | None = None,
    broadcasts: list[BroadcastMessage] | None = None,
) -> dict | None:
    active_items = broadcasts or []
    shutdown_broadcasts = [item for item in active_items if item.type == "shutdown"]
    if broadcast is not None and broadcast.type == "shutdown" and broadcast.id not in {item.id for item in shutdown_broadcasts}:
        if is_shutdown_broadcast_live(broadcast):
            shutdown_broadcasts.insert(0, broadcast)

    shutdown_related = (
        action == "sync"
        or bool(shutdown_broadcasts)
        or (broadcast is not None and broadcast.type == "shutdown")
    )
    if not shutdown_related:
        return None

    return {
        "type": "shutdown",
        "action": action,
        "broadcast": serialize_broadcast_message(broadcast) if broadcast and broadcast.type == "shutdown" else None,
        "broadcasts": [serialize_broadcast_message(item) for item in shutdown_broadcasts],
        "active": bool(shutdown_broadcasts),
    }


def is_shutdown_broadcast_live(broadcast: BroadcastMessage) -> bool:
    from app.repository.super_admin_repository import is_broadcast_live

    return broadcast.type == "shutdown" and is_broadcast_live(broadcast.is_active, broadcast.expires_at)


class ConnectionManager:
    def __init__(self):
        # Maps user_id (str) -> list of active WebSocket connections
        self.active_connections: Dict[str, List[WebSocket]] = {}
        # Maps user_id (str) -> set of recently-broadcast notification IDs
        # Prevents the same notification being sent twice when a user has
        # multiple sockets open (e.g. React Strict-Mode double-mount race)
        self._recently_sent: Dict[str, Set[str]] = {}

    async def connect(self, websocket: WebSocket, user_id: str, *, already_accepted: bool = False):
        if not already_accepted:
            await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []

        # Deduplicate socket objects – the same object must not appear twice
        if websocket not in self.active_connections[user_id]:
            self.active_connections[user_id].append(websocket)

        logger.info("WS connected user={} total_conns={}", user_id, len(self.active_connections[user_id]))

    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        logger.info(f"WS disconnected  user={user_id}")


    def _is_recently_sent(self, user_id: str, notification_id: str) -> bool:
        """Return True if this notification was already broadcast to this user."""
        return notification_id in self._recently_sent.get(user_id, set())

    def _mark_sent(self, user_id: str, notification_id: str, ttl_seconds: int = 10):
        """Record that this notification was sent; auto-expire after ttl_seconds."""
        if user_id not in self._recently_sent:
            self._recently_sent[user_id] = set()
        self._recently_sent[user_id].add(notification_id)

        # Schedule automatic cleanup so the set doesn't grow forever
        async def _cleanup():
            await asyncio.sleep(ttl_seconds)
            if user_id in self._recently_sent:
                self._recently_sent[user_id].discard(notification_id)

        try:
            loop = asyncio.get_running_loop()
            loop.create_task(_cleanup())
        except RuntimeError:
            pass  # No running loop – cleanup will happen on next boot

    async def broadcast_to_user(self, message: dict, user_id: str):
        """
        Send *message* to every active socket for *user_id*.

        If the message carries a notification id that was already sent to this
        user within the last 10 seconds the entire broadcast is skipped – this
        is the definitive guard against double-toasts caused by multiple sockets.
        """
        if user_id not in self.active_connections:
            return

        # Per-user dedup on notification id
        notif_id = (message.get("notification") or {}).get("id")
        if notif_id:
            if self._is_recently_sent(user_id, notif_id):
                logger.info(f"WS broadcast SKIPPED (duplicate)  "f"user={user_id}  notif_id={notif_id}")
                return
            self._mark_sent(user_id, notif_id)

        connections = list(self.active_connections[user_id])
        stale = []
        for ws in connections:
            try:
                await ws.send_json(message)
            except Exception as exc:
                logger.error(f"WS send error  user={user_id}: {exc}")
                stale.append(ws)

        for ws in stale:
            self.disconnect(ws, user_id)

    async def broadcast_to_all(self, message: dict) -> None:
        """Push a platform-wide message to every connected WebSocket client."""
        recipient_count = 0
        for user_id in list(self.active_connections.keys()):
            connections = list(self.active_connections.get(user_id, []))
            if not connections:
                continue
            recipient_count += 1
            stale: list[WebSocket] = []
            for ws in connections:
                try:
                    await ws.send_json(message)
                except Exception as exc:
                    logger.error("WS broadcast_to_all send error user=%s: %s", user_id, exc)
                    stale.append(ws)
            for ws in stale:
                self.disconnect(ws, user_id)
        logger.info(
            "WS broadcast_to_all type=%s action=%s recipients=%s",
            message.get("type"),
            message.get("action"),
            recipient_count,
        )


# Singleton – one manager for the entire process
manager = ConnectionManager()


async def push_platform_broadcast_update(
    *,
    action: str,
    broadcast: BroadcastMessage | None = None,
    active_broadcasts: list[BroadcastMessage] | None = None,
) -> None:
    """Notify connected clients about platform broadcast changes in real time."""
    try:
        await manager.broadcast_to_all(
            build_broadcast_ws_message(action=action, broadcast=broadcast, broadcasts=active_broadcasts)
        )
        shutdown_message = build_shutdown_ws_message(
            action=action,
            broadcast=broadcast,
            broadcasts=active_broadcasts,
        )
        if shutdown_message is not None:
            await manager.broadcast_to_all(shutdown_message)
    except Exception as exc:
        logger.error("Platform broadcast push failed action=%s: %s", action, exc)


async def send_active_broadcasts_to_user(user_id: str, active_broadcasts: list[BroadcastMessage]) -> None:
    """Send the current active broadcast snapshot to one connected user."""
    await manager.broadcast_to_user(
        build_broadcast_ws_message(action="sync", broadcasts=active_broadcasts),
        user_id,
    )
    shutdown_message = build_shutdown_ws_message(action="sync", broadcasts=active_broadcasts)
    if shutdown_message is not None:
        await manager.broadcast_to_user(shutdown_message, user_id)


class NotificationService:
    @staticmethod
    async def send_notification(db: AsyncSession,*,user_id: UUID,org_id: UUID,type: str,title: str,message: str,sender_id: Optional[UUID] = None,link: Optional[str] = None) -> Notification:
        """
        1. Save to database (with 10-second dedup guard in the repository).
        2. If the record is brand-new, broadcast via WebSocket.
           If it is a duplicate that was suppressed, skip the broadcast.
        """
        # 1. Persist (dedup logic lives in the repository)
        notification, was_newly_created = await notify_repo.create_notification_db(db,user_id=user_id,org_id=org_id,type=type,title=title,message=message,sender_id=sender_id,link=link)

        # 2. Only broadcast for genuinely new notifications
        if not was_newly_created:
            logger.info(f"DB-level duplicate suppressed  "f"user={user_id}  type={type}  link={link}")
            return notification

        try:
            ws_payload = {
                "type": "new_notification",
                "notification": {
                    "id": str(notification.id),
                    "user_id": str(notification.user_id),
                    "org_id": str(notification.org_id),
                    "type": notification.type,
                    "title": notification.title,
                    "message": notification.message,
                    "link": notification.link,
                    "is_read": notification.is_read,
                    "created_at": (
                        notification.created_at.isoformat()
                        if notification.created_at
                        else None
                    ),
                },
            }
            # broadcast_to_user has its own per-user dedup layer
            await manager.broadcast_to_user(ws_payload, str(user_id))
        except Exception as exc:
            logger.error(f"WS broadcast failed  user={user_id}: {exc}")

        return notification


notification_service = NotificationService()
