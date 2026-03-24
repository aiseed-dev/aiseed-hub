from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_follower
from app.models.blog_post import BlogPost
from app.models.event import Event
from app.models.follow import Follow
from app.models.follower import Follower
from app.models.maker import Maker

router = APIRouter(prefix="/feed")


@router.get("")
async def get_feed(
    limit: int = Query(20, le=50),
    before: datetime | None = None,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Get feed of recent content from followed makers."""
    # Get followed maker IDs
    follow_q = select(Follow.maker_id).where(Follow.follower_id == follower.follower_id)
    follow_result = await db.execute(follow_q)
    maker_ids = [row[0] for row in follow_result.all()]

    if not maker_ids:
        return {"items": []}

    items = []

    # Blog posts
    blog_q = (
        select(BlogPost, Maker.name, Maker.avatar_url)
        .join(Maker, BlogPost.maker_id == Maker.maker_id)
        .where(BlogPost.maker_id.in_(maker_ids))
    )
    if before:
        blog_q = blog_q.where(BlogPost.published_at < before)
    blog_q = blog_q.order_by(BlogPost.published_at.desc()).limit(limit)
    blog_result = await db.execute(blog_q)
    for post, maker_name, maker_avatar in blog_result.all():
        items.append({
            "type": "blog",
            "maker": {"id": post.maker_id, "name": maker_name, "avatar": maker_avatar},
            "title": post.title,
            "excerpt": post.excerpt,
            "url": post.url,
            "thumbnail": post.thumbnail,
            "published_at": post.published_at.isoformat() if post.published_at else None,
        })

    # Events
    event_q = (
        select(Event, Maker.name, Maker.avatar_url)
        .join(Maker, Event.maker_id == Maker.maker_id)
        .where(Event.maker_id.in_(maker_ids))
    )
    if before:
        event_q = event_q.where(Event.created_at < before)
    event_q = event_q.order_by(Event.created_at.desc()).limit(limit)
    event_result = await db.execute(event_q)
    for event, maker_name, maker_avatar in event_result.all():
        items.append({
            "type": "event",
            "maker": {"id": event.maker_id, "name": maker_name, "avatar": maker_avatar},
            "title": event.title,
            "date": str(event.event_date) if event.event_date else None,
            "url": event.url,
            "thumbnail": event.thumbnail,
            "published_at": event.created_at.isoformat() if event.created_at else None,
        })

    # Sort by published_at descending and limit
    items.sort(key=lambda x: x.get("published_at") or "", reverse=True)
    return {"ok": True, "items": items[:limit]}
