from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func

from app.database import get_db
from app.middleware.auth import get_current_maker
from app.models.follow import Follow
from app.models.maker import Maker
from app.models.product import Product

router = APIRouter(prefix="/makers")


# --- Public endpoints ---


@router.get("")
async def list_makers(
    region: str | None = None,
    category: str | None = None,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """List makers with listing=True."""
    q = select(Maker).where(Maker.listing.is_(True))
    if region:
        q = q.where(Maker.region == region)
    if category:
        q = q.where(Maker.category == category)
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


@router.get("/{maker_id}")
async def get_maker(maker_id: str, db: AsyncSession = Depends(get_db)):
    """Get a maker's public profile."""
    result = await db.execute(select(Maker).where(Maker.maker_id == maker_id))
    maker = result.scalar_one_or_none()
    if not maker:
        raise HTTPException(status_code=404, detail={
            "ok": False, "error": {"code": "NOT_FOUND", "message": "作り手が見つかりません"}
        })

    # Get products
    products_result = await db.execute(
        select(Product).where(Product.maker_id == maker_id).order_by(Product.sort_order)
    )
    products = products_result.scalars().all()

    # Get follower count
    count_result = await db.execute(
        select(func.count()).select_from(Follow).where(Follow.maker_id == maker_id)
    )
    follower_count = count_result.scalar() or 0

    return {
        "ok": True,
        "maker_id": maker.maker_id,
        "name": maker.name,
        "description": maker.description,
        "avatar_url": maker.avatar_url,
        "region": maker.region,
        "category": maker.category,
        "site_url": maker.site_url,
        "follower_count": follower_count,
        "products": [
            {
                "id": p.product_id,
                "name": p.name,
                "description": p.description,
                "price": p.price,
                "season": p.season,
                "thumbnail": p.thumbnail,
            }
            for p in products
        ],
    }


# --- Maker-authenticated endpoints ---


@router.get("/{maker_id}/followers", tags=["maker"])
async def get_followers_stats(
    maker_id: str,
    maker: Maker = Depends(get_current_maker),
    db: AsyncSession = Depends(get_db),
):
    """Get follower statistics for a maker."""
    if maker.maker_id != maker_id:
        raise HTTPException(status_code=403, detail={
            "ok": False, "error": {"code": "FORBIDDEN", "message": "権限がありません"}
        })

    now = datetime.now(timezone.utc)
    total_q = select(func.count()).select_from(Follow).where(Follow.maker_id == maker_id)
    total = (await db.execute(total_q)).scalar() or 0

    week_q = total_q.where(Follow.created_at >= now - timedelta(days=7))
    recent_7d = (await db.execute(week_q)).scalar() or 0

    month_q = select(func.count()).select_from(Follow).where(
        Follow.maker_id == maker_id, Follow.created_at >= now - timedelta(days=30)
    )
    recent_30d = (await db.execute(month_q)).scalar() or 0

    return {"ok": True, "total": total, "recent_7d": recent_7d, "recent_30d": recent_30d}
