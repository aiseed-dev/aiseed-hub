import secrets
import time
from datetime import datetime, timedelta, timezone

import httpx
import jwt
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token as google_id_token

from app.config import settings

# Cache for Apple's public keys
_apple_keys_cache: dict = {"keys": None, "fetched_at": 0}


def verify_google_token(token: str) -> dict:
    """Verify a Google ID token and return the claims."""
    claims = google_id_token.verify_oauth2_token(
        token, GoogleRequest(), settings.google_client_id
    )
    return {
        "sub": claims["sub"],
        "email": claims.get("email"),
        "name": claims.get("name"),
        "picture": claims.get("picture"),
    }


def _fetch_apple_public_keys() -> list[dict]:
    """Fetch and cache Apple's public keys for JWT verification."""
    now = time.time()
    if _apple_keys_cache["keys"] and now - _apple_keys_cache["fetched_at"] < 3600:
        return _apple_keys_cache["keys"]

    resp = httpx.get("https://appleid.apple.com/auth/keys")
    resp.raise_for_status()
    keys = resp.json()["keys"]
    _apple_keys_cache["keys"] = keys
    _apple_keys_cache["fetched_at"] = now
    return keys


def verify_apple_token(token: str) -> dict:
    """Verify an Apple ID token using Apple's public keys."""
    apple_keys = _fetch_apple_public_keys()

    # Decode header to find the right key
    header = jwt.get_unverified_header(token)
    kid = header["kid"]

    matching_key = None
    for key_data in apple_keys:
        if key_data["kid"] == kid:
            matching_key = key_data
            break
    if not matching_key:
        raise ValueError("Apple public key not found for kid: " + kid)

    public_key = jwt.algorithms.RSAAlgorithm.from_jwk(matching_key)
    claims = jwt.decode(
        token,
        public_key,
        algorithms=["RS256"],
        audience=settings.apns_bundle_id,
        issuer="https://appleid.apple.com",
    )
    return {
        "sub": claims["sub"],
        "email": claims.get("email"),
        "name": None,
        "picture": None,
    }


def generate_session_token(follower_id: str) -> str:
    """Generate a signed JWT session token for a follower.

    Contains follower_id and expiration (SESSION_TTL_DAYS).
    """
    now = datetime.now(timezone.utc)
    payload = {
        "sub": follower_id,
        "iat": now,
        "exp": now + timedelta(days=settings.session_ttl_days),
    }
    return jwt.encode(payload, settings.session_secret, algorithm="HS256")


def verify_session_token(token: str) -> str:
    """Verify a session JWT and return the follower_id.

    Raises jwt.ExpiredSignatureError if TTL exceeded.
    Raises jwt.InvalidTokenError for any other validation failure.
    """
    payload = jwt.decode(token, settings.session_secret, algorithms=["HS256"])
    return payload["sub"]


def generate_site_token(maker_id: str) -> str:
    """Generate a random site token for a maker.

    Format: st_{maker_id}_{random_hex}
    The maker_id is embedded for O(1) lookup at auth time.
    """
    return f"st_{maker_id}_{secrets.token_hex(32)}"
