from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

import bcrypt

from app.database import get_db
from app.middleware.auth import get_current_maker
from app.models.blog_post import BlogPost
from app.models.event import Event
from app.models.follow import Follow
from app.models.maker import Maker
from app.models.product import Product
from sqlalchemy import func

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
    return [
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
    ]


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


class SyncSite(BaseModel):
    name: str
    url: str
    description: str | None = None
    region: str | None = None
    category: str | None = None
    language: str = "ja"


class SyncProduct(BaseModel):
    id: str
    name: str
    description: str | None = None
    price: str | None = None
    season: str | None = None
    thumbnail: str | None = None


class SyncRequest(BaseModel):
    site: SyncSite
    products: list[SyncProduct] = []
    events: list[dict] = []
    blog: list[dict] = []


@router.post("/sync", status_code=200, tags=["maker"])
async def sync_site(
    body: SyncRequest,
    maker: Maker = Depends(get_current_maker),
    db: AsyncSession = Depends(get_db),
):
    """Sync site data from aiseed web creator."""
    # Update maker info
    maker.name = body.site.name
    maker.site_url = body.site.url
    maker.description = body.site.description
    maker.region = body.site.region
    maker.category = body.site.category
    maker.language = body.site.language

    # Sync products: delete existing, insert new
    await db.execute(delete(Product).where(Product.maker_id == maker.maker_id))
    for i, p in enumerate(body.products):
        db.add(Product(
            maker_id=maker.maker_id,
            product_id=p.id,
            name=p.name,
            description=p.description,
            price=p.price,
            season=p.season,
            thumbnail=p.thumbnail,
            sort_order=i,
        ))

    # Sync events
    await db.execute(delete(Event).where(Event.maker_id == maker.maker_id))
    for ev in body.events:
        db.add(Event(
            maker_id=maker.maker_id,
            title=ev.get("title", ""),
            description=ev.get("description"),
            event_date=ev.get("date"),
            url=ev.get("url"),
            thumbnail=ev.get("thumbnail"),
        ))

    # Sync blog posts
    await db.execute(delete(BlogPost).where(BlogPost.maker_id == maker.maker_id))
    for post in body.blog:
        db.add(BlogPost(
            maker_id=maker.maker_id,
            title=post.get("title", ""),
            excerpt=post.get("excerpt"),
            url=post.get("url", ""),
            thumbnail=post.get("thumbnail"),
            published_at=post.get("published_at"),
        ))

    await db.commit()

    return {
        "ok": True,
        "maker_id": maker.maker_id,
        "synced": {
            "products": len(body.products),
            "events": len(body.events),
            "blog": len(body.blog),
        },
    }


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

    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    total_q = select(func.count()).select_from(Follow).where(Follow.maker_id == maker_id)
    total = (await db.execute(total_q)).scalar() or 0

    week_q = total_q.where(Follow.created_at >= now - timedelta(days=7))
    recent_7d = (await db.execute(week_q)).scalar() or 0

    month_q = select(func.count()).select_from(Follow).where(
        Follow.maker_id == maker_id, Follow.created_at >= now - timedelta(days=30)
    )
    recent_30d = (await db.execute(month_q)).scalar() or 0

    return {"total": total, "recent_7d": recent_7d, "recent_30d": recent_30d}
