"""Notifications go to a Bifrost hub (https://github.com/zurdi15/bifrost): its inbox,
and through its alert rules the phones running the Bifrost app."""

import hashlib
import logging

import httpx

from ..config import Settings

logger = logging.getLogger(__name__)

REASONS = {
    401: "el token no es válido o está revocado",
    403: "el token no puede notificar (hace falta uno de productor)",
    429: "demasiados avisos seguidos",
}


async def send_notification(
    settings: Settings, title: str, body: str, *, status: str = "info", tag: str | None = None
) -> tuple[bool, str | None]:
    """POST /api/v1/notify. Returns (sent, error); never raises."""
    if not settings.notify_enabled:
        return False, "faltan BIFROST_URL y BIFROST_NOTIFY_TOKEN"
    payload: dict[str, str] = {
        "title": title[:200],
        "body": body[:4000],
        "status": status,
        "category": "system",
        "project": "muninn",
        "source": "muninn",
    }
    if tag:
        payload["tag"] = tag
    if settings.public_url:
        payload["url"] = settings.public_url
    # The same notice twice (a retry, a second instance) lands once.
    key = hashlib.sha256(f"{tag}\n{title}\n{body}".encode()).hexdigest()[:40]
    headers = {"Authorization": f"Bearer {settings.bifrost_notify_token}", "Idempotency-Key": key}
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                f"{settings.bifrost_url.rstrip('/')}/api/v1/notify", json=payload, headers=headers
            )
    except httpx.HTTPError as exc:
        logger.warning("Bifrost unreachable: %s", exc.__class__.__name__)
        return False, f"no se pudo contactar con Bifrost ({exc.__class__.__name__})"
    if response.status_code in (200, 201):
        return True, None
    reason = REASONS.get(response.status_code, response.text[:200])
    logger.warning("Bifrost refused the notification: %s %s", response.status_code, reason)
    return False, f"Bifrost respondió {response.status_code}: {reason}"
