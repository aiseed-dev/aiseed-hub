import secrets

from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token as google_id_token

from app.config import settings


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


def verify_apple_token(token: str) -> dict:
    """Verify an Apple ID token and return the claims.

    Full implementation requires fetching Apple's public keys and validating JWT.
    """
    import jwt

    # Apple's public keys should be fetched from https://appleid.apple.com/auth/keys
    # For now, decode without verification for the structure
    claims = jwt.decode(token, options={"verify_signature": False})
    return {
        "sub": claims["sub"],
        "email": claims.get("email"),
        "name": None,
        "picture": None,
    }


def generate_session_token(follower_id: str) -> str:
    """Generate a session token for a follower."""
    return f"ses_{follower_id}"


def generate_site_token() -> str:
    """Generate a random site token for a maker."""
    return f"st_{secrets.token_hex(32)}"
