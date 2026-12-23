import logging

import httpx

from app.config import settings

logger = logging.getLogger("kazilink.alerts")


def notify_new_request(
    client_name: str,
    client_contact: str,
    message: str,
    provider_id: int | None,
) -> None:
    """Send a notification when a client submits a service request."""
    text = (
        f"New KaziLink request\n"
        f"Provider ID: {provider_id or 'any'}\n"
        f"Client: {client_name}\n"
        f"Contact: {client_contact}\n"
        f"Message: {message}"
    )
    logger.warning("NEW REQUEST | %s", text)

    if settings.alert_webhook_url:
        try:
            httpx.post(
                settings.alert_webhook_url,
                json={"text": text},
                timeout=5,
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("webhook notify failed: %s", exc)