import secrets

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_follower
from app.models.follower import Follower
from app.services.auth_service import (
    generate_session_token,
    verify_apple_token,
    verify_google_token,
)

router = APIRouter(prefix="/auth")
limiter = Limiter(key_func=get_remote_address)


class SignInRequest(BaseModel):
    provider: str  # "google" or "apple"
    id_token: str


class DeviceTokenRequest(BaseModel):
    os_type: str  # "ios" or "android"
    device_token: str


@router.post("/signin")
@limiter.limit("10/minute")
async def signin(request: Request, body: SignInRequest, db: AsyncSession = Depends(get_db)):
    """Sign in with Google or Apple ID token."""
    if body.provider == "google":
        claims = verify_google_token(body.id_token)
    elif body.provider == "apple":
        claims = verify_apple_token(body.id_token)
    else:
        raise HTTPException(status_code=400, detail={
            "ok": False, "error": {"code": "INVALID_REQUEST", "message": "provider は google または apple を指定してください"}
        })

    sub = claims["sub"]

    # Check if user already exists
    result = await db.execute(select(Follower).where(Follower.auth_sub == sub))
    follower = result.scalar_one_or_none()
    is_new = False

    if not follower:
        follower_id = f"u_{secrets.token_hex(12)}"
        follower = Follower(
            follower_id=follower_id,
            auth_provider=body.provider,
            auth_sub=sub,
            display_name=claims.get("name"),
            avatar_url=claims.get("picture"),
        )
        db.add(follower)
        await db.commit()
        await db.refresh(follower)
        is_new = True

    session_token = generate_session_token(follower.follower_id)

    return {
        "ok": True,
        "user": {
            "follower_id": follower.follower_id,
            "display_name": follower.display_name,
            "is_new": is_new,
        },
        "session_token": session_token,
    }


@router.post("/token")
async def register_device_token(
    body: DeviceTokenRequest,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Register or update device token for push notifications."""
    if body.os_type not in ("ios", "android"):
        raise HTTPException(status_code=400, detail={
            "ok": False, "error": {"code": "INVALID_REQUEST", "message": "os_type は ios または android を指定してください"}
        })

    follower.device_token = body.device_token
    follower.os_type = body.os_type
    await db.commit()

    return {"ok": True}
