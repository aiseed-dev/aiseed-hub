import json
import logging
import time

import httpx
import jwt

from app.config import settings

logger = logging.getLogger(__name__)

_apns_jwt_cache: dict = {"token": None, "issued_at": 0}


def _get_apns_jwt() -> str:
    """Generate or return cached APNs JWT (valid for 50 minutes, Apple allows 60)."""
    now = int(time.time())
    if _apns_jwt_cache["token"] and now - _apns_jwt_cache["issued_at"] < 3000:
        return _apns_jwt_cache["token"]

    with open(settings.apns_key_path, "r") as f:
        private_key = f.read()

    token = jwt.encode(
        {"iss": settings.apns_team_id, "iat": now},
        private_key,
        algorithm="ES256",
        headers={"kid": settings.apns_key_id},
    )
    _apns_jwt_cache["token"] = token
    _apns_jwt_cache["issued_at"] = now
    return token


async def send_apns(device_token: str, title: str, body: str, url: str | None = None) -> bool:
    """Send a push notification via APNs HTTP/2."""
    apns_url = f"https://api.push.apple.com/3/device/{device_token}"
    payload = {
        "aps": {
            "alert": {"title": title, "body": body},
            "sound": "default",
        },
    }
    if url:
        payload["url"] = url

    headers = {
        "authorization": f"bearer {_get_apns_jwt()}",
        "apns-topic": settings.apns_bundle_id,
        "apns-push-type": "alert",
    }

    try:
        async with httpx.AsyncClient(http2=True) as client:
            resp = await client.post(apns_url, headers=headers, content=json.dumps(payload))
        if resp.status_code == 200:
            return True
        logger.warning("APNs error %d: %s (token=%s...)", resp.status_code, resp.text, device_token[:16])
        return False
    except Exception:
        logger.exception("APNs send failed (token=%s...)", device_token[:16])
        return False
