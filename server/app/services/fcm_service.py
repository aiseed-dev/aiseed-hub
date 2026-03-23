import json
import logging

import httpx
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import service_account

from app.config import settings

logger = logging.getLogger(__name__)

_fcm_credentials = None


def _get_access_token() -> str:
    """Get a valid FCM access token using the service account."""
    global _fcm_credentials
    if _fcm_credentials is None:
        _fcm_credentials = service_account.Credentials.from_service_account_file(
            settings.fcm_service_account_path,
            scopes=["https://www.googleapis.com/auth/firebase.messaging"],
        )
    if not _fcm_credentials.valid:
        _fcm_credentials.refresh(GoogleRequest())
    return _fcm_credentials.token


async def send_fcm(device_token: str, title: str, body: str, url: str | None = None) -> bool:
    """Send a push notification via FCM HTTP v1 API."""
    fcm_url = f"https://fcm.googleapis.com/v1/projects/{settings.fcm_project_id}/messages:send"

    message = {
        "message": {
            "token": device_token,
            "notification": {"title": title, "body": body},
        }
    }
    if url:
        message["message"]["data"] = {"url": url}

    headers = {
        "Authorization": f"Bearer {_get_access_token()}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(fcm_url, headers=headers, content=json.dumps(message))
        if resp.status_code == 200:
            return True
        logger.warning("FCM error %d: %s (token=%s...)", resp.status_code, resp.text, device_token[:16])
        return False
    except Exception:
        logger.exception("FCM send failed (token=%s...)", device_token[:16])
        return False
