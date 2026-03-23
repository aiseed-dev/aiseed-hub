import jwt
from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import bcrypt

from app.database import get_db
from app.models.follower import Follower
from app.models.maker import Maker
from app.services.auth_service import verify_session_token


def _bearer_token(request: Request) -> str:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "AUTH_REQUIRED", "message": "認証ヘッダーがありません"}})
    return auth[7:]


async def get_current_maker(
    token: str = Depends(_bearer_token),
    db: AsyncSession = Depends(get_db),
) -> Maker:
    """Validate site_token and return the corresponding Maker.

    Token format: st_{maker_id}_{random_hex}
    Uses maker_id from token for O(1) lookup, then bcrypt verify.
    """
    if not token.startswith("st_"):
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "INVALID_TOKEN", "message": "サイトトークンが無効です"}})

    parts = token[3:].rsplit("_", 1)
    if len(parts) != 2:
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "INVALID_TOKEN", "message": "サイトトークンが無効です"}})

    maker_id_candidate = parts[0]
    result = await db.execute(select(Maker).where(Maker.maker_id == maker_id_candidate))
    maker = result.scalar_one_or_none()
    if maker and bcrypt.checkpw(token.encode(), maker.site_token.encode()):
        return maker

    raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "INVALID_TOKEN", "message": "サイトトークンが無効です"}})


async def get_current_follower(
    token: str = Depends(_bearer_token),
    db: AsyncSession = Depends(get_db),
) -> Follower:
    """Validate signed JWT session token and return Follower.

    Verifies signature (SESSION_SECRET) and TTL (SESSION_TTL_DAYS).
    """
    try:
        follower_id = verify_session_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "SESSION_EXPIRED", "message": "セッションの有効期限が切れました。再度サインインしてください"}})
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "INVALID_TOKEN", "message": "セッショントークンが無効です"}})

    result = await db.execute(select(Follower).where(Follower.follower_id == follower_id))
    follower = result.scalar_one_or_none()
    if not follower:
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "INVALID_TOKEN", "message": "セッショントークンが無効です"}})
    return follower
