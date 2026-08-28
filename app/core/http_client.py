from typing import Optional
import ipaddress
import socket
from urllib.parse import urlparse

import httpx
from app.core.logging import get_logger

logger = get_logger()

_client: Optional[httpx.AsyncClient] = None

_BLOCKED_HOSTNAMES = frozenset({"localhost", "metadata.google.internal"})


def _is_blocked_ip(addr: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
    )


def is_safe_external_url(url: str, *, allowed_schemes: frozenset[str] = frozenset({"https", "http"})) -> bool:
    """Return True if URL is a public http(s) endpoint safe to fetch server-side."""
    try:
        parsed = urlparse(url.strip())
    except Exception:
        return False

    if parsed.scheme.lower() not in allowed_schemes:
        return False

    host = (parsed.hostname or "").strip().lower()
    if not host or host in _BLOCKED_HOSTNAMES:
        return False

    if host.endswith((".local", ".internal", ".localhost")):
        return False

    try:
        addr = ipaddress.ip_address(host)
        return not _is_blocked_ip(addr)
    except ValueError:
        pass

    try:
        for info in socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80)):
            resolved = info[4][0]
            try:
                if _is_blocked_ip(ipaddress.ip_address(resolved)):
                    logger.warning("Blocked SSRF target: %s resolves to %s", host, resolved)
                    return False
            except ValueError:
                continue
    except socket.gaierror:
        logger.warning("Blocked URL with unresolvable host: %s", host)
        return False

    return True


def init_http_client() -> httpx.AsyncClient:
    """Initialize a single shared AsyncClient for the whole app."""
    global _client  # Made global to use throughout the app
    if _client is not None:
        return _client

    timeout = httpx.Timeout(connect=5.0, # time to TCP connection
                            read=35.0,  # Waiting for response data need to update according to AI max response time
                            write=15.0, # time to send request body
                            pool=5.0)   # waiting time for freeing up of a connection
    limits = httpx.Limits(max_connections=200, max_keepalive_connections=50, keepalive_expiry=30.0)

    _client = httpx.AsyncClient(timeout=timeout, limits=limits, follow_redirects=True)
    logger.info("Shared HTTP client initialized")
    return _client


async def close_http_client() -> None:
    global _client
    if _client is None:
        return
    try:
        await _client.aclose()
        logger.info("Shared HTTP client closed")
    finally:
        _client = None


def get_http_client() -> httpx.AsyncClient:
    """
    FastAPI dependency that returns the shared client.
    """
    if _client is None:
        return init_http_client()
    return _client

