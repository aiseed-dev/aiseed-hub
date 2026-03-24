from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.follow import Follow
from app.models.maker import Maker

router = APIRouter(prefix="/discover")


@router.get("")
async def discover(
    region: str | None = None,
    category: str | None = None,
    sort: str = Query("recent", pattern="^(recent|popular)$"),
    limit: int = Query(20, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Discover makers."""
    q = select(Maker).where(Maker.listing.is_(True))

    if region:
        q = q.where(Maker.region == region)
    if category:
        q = q.where(Maker.category == category)

    if sort == "popular":
        # Subquery for follower count
        follower_count = (
            select(func.count())
            .select_from(Follow)
            .where(Follow.maker_id == Maker.maker_id)
            .correlate(Maker)
            .scalar_subquery()
        )
        q = q.order_by(follower_count.desc())
    else:
        q = q.order_by(Maker.created_at.desc())

    q = q.limit(limit)
    result = await db.execute(q)
    makers = result.scalars().all()

    return {
        "ok": True,
        "makers": [
            {
                "maker_id": m.maker_id,
                "name": m.name,
                "description": m.description,
                "avatar_url": m.avatar_url,
                "region": m.region,
                "category": m.category,
                "site_url": m.site_url,
            }
            for m in makers
        ],
    }
