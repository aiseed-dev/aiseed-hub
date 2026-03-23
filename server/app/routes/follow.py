from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_follower
from app.models.follow import Follow
from app.models.follower import Follower
from app.models.maker import Maker

router = APIRouter(prefix="/follow")


@router.get("")
async def list_follows(
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """List all maker_ids the current follower is following."""
    result = await db.execute(
        select(Follow.maker_id).where(Follow.follower_id == follower.follower_id)
    )
    maker_ids = [row[0] for row in result.all()]
    return {"ok": True, "maker_ids": maker_ids}


@router.get("/{maker_id}/status")
async def follow_status(
    maker_id: str,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Check if the current follower is following a specific maker."""
    result = await db.execute(
        select(Follow).where(Follow.follower_id == follower.follower_id, Follow.maker_id == maker_id)
    )
    is_following = result.scalar_one_or_none() is not None
    return {"ok": True, "following": is_following}


@router.post("/{maker_id}")
async def follow_maker(
    maker_id: str,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Follow a maker."""
    # Check maker exists
    result = await db.execute(select(Maker).where(Maker.maker_id == maker_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail={
            "ok": False, "error": {"code": "NOT_FOUND", "message": "作り手が見つかりません"}
        })

    # Check if already following
    existing = await db.execute(
        select(Follow).where(Follow.follower_id == follower.follower_id, Follow.maker_id == maker_id)
    )
    if existing.scalar_one_or_none():
        return {"ok": True, "message": "既にフォローしています"}

    db.add(Follow(follower_id=follower.follower_id, maker_id=maker_id))
    await db.commit()
    return {"ok": True}


@router.delete("/{maker_id}")
async def unfollow_maker(
    maker_id: str,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Unfollow a maker."""
    await db.execute(
        delete(Follow).where(Follow.follower_id == follower.follower_id, Follow.maker_id == maker_id)
    )
    await db.commit()
    return {"ok": True}
