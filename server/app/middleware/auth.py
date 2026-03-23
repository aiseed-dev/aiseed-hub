from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import bcrypt

from app.database import get_db
from app.models.follower import Follower
from app.models.maker import Maker


def _bearer_token(request: Request) -> str:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "AUTH_REQUIRED", "message": "認証ヘッダーがありません"}})
    return auth[7:]


async def get_current_maker(
    token: str = Depends(_bearer_token),
    db: AsyncSession = Depends(get_db),
) -> Maker:
    """Validate site_token and return the corresponding Maker."""
    result = await db.execute(select(Maker))
    makers = result.scalars().all()
    for maker in makers:
        if bcrypt.checkpw(token.encode(), maker.site_token.encode()):
            return maker
    raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "INVALID_TOKEN", "message": "サイトトークンが無効です"}})


async def get_current_follower(
    token: str = Depends(_bearer_token),
    db: AsyncSession = Depends(get_db),
) -> Follower:
    """Validate session_token (stored as follower_id lookup) and return Follower.

    In production, session tokens would be stored in a sessions table.
    For simplicity, we treat the token as the follower_id prefixed with 'ses_'.
    """
    # Session token format: ses_<follower_id>
    if not token.startswith("ses_"):
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "INVALID_TOKEN", "message": "セッショントークンが無効です"}})
    follower_id = token[4:]
    result = await db.execute(select(Follower).where(Follower.follower_id == follower_id))
    follower = result.scalar_one_or_none()
    if not follower:
        raise HTTPException(status_code=401, detail={"ok": False, "error": {"code": "INVALID_TOKEN", "message": "セッショントークンが無効です"}})
    return follower
