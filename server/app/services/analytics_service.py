from datetime import datetime, timedelta, timezone

from sqlalchemy import case, cast, Date, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.pageview import Pageview


async def get_summary(db: AsyncSession, maker_id: str, days: int = 30) -> dict:
    """Return analytics summary for a maker over the given period."""
    since = datetime.now(timezone.utc) - timedelta(days=days)
    base = select(Pageview).where(Pageview.site_id == maker_id, Pageview.created_at >= since)

    # Total views
    total_q = select(func.count()).select_from(base.subquery())
    total = (await db.execute(total_q)).scalar() or 0

    # Unique visitors (count distinct anonymous session visitor IDs)
    uv_q = (
        select(func.count(func.distinct(Pageview.vid)))
        .where(Pageview.site_id == maker_id, Pageview.created_at >= since, Pageview.vid.isnot(None))
    )
    unique_visitors = (await db.execute(uv_q)).scalar() or 0

    # By source
    src_q = (
        select(Pageview.source, func.count().label("cnt"))
        .where(Pageview.site_id == maker_id, Pageview.created_at >= since)
        .group_by(Pageview.source)
    )
    src_rows = (await db.execute(src_q)).all()
    by_source = {row.source or "direct": row.cnt for row in src_rows}

    # By product
    prod_q = (
        select(Pageview.product, func.count().label("cnt"))
        .where(Pageview.site_id == maker_id, Pageview.created_at >= since, Pageview.product.isnot(None))
        .group_by(Pageview.product)
        .order_by(func.count().desc())
    )
    prod_rows = (await db.execute(prod_q)).all()
    by_product = [{"product": row.product, "views": row.cnt} for row in prod_rows]

    # By page
    page_q = (
        select(Pageview.page, func.count().label("cnt"))
        .where(Pageview.site_id == maker_id, Pageview.created_at >= since)
        .group_by(Pageview.page)
        .order_by(func.count().desc())
    )
    page_rows = (await db.execute(page_q)).all()
    by_page = [{"page": row.page, "views": row.cnt} for row in page_rows]

    # By day
    day_q = (
        select(cast(Pageview.created_at, Date).label("day"), func.count().label("cnt"))
        .where(Pageview.site_id == maker_id, Pageview.created_at >= since)
        .group_by("day")
        .order_by("day")
    )
    day_rows = (await db.execute(day_q)).all()
    by_day = [{"date": str(row.day), "views": row.cnt} for row in day_rows]

    # Device (mobile < 768px)
    device_q = (
        select(
            func.count().filter(Pageview.screen_w < 768).label("mobile"),
            func.count().filter(Pageview.screen_w >= 768).label("desktop"),
        )
        .where(Pageview.site_id == maker_id, Pageview.created_at >= since, Pageview.screen_w.isnot(None))
    )
    device_row = (await db.execute(device_q)).one()

    return {
        "period": f"{days}d",
        "total_views": total,
        "unique_visitors": unique_visitors,
        "by_source": by_source,
        "by_product": by_product,
        "by_page": by_page,
        "by_day": by_day,
        "device": {"mobile": device_row.mobile, "desktop": device_row.desktop},
    }


async def get_realtime(db: AsyncSession, maker_id: str) -> dict:
    """Return realtime analytics (last 30 minutes)."""
    since = datetime.now(timezone.utc) - timedelta(minutes=30)

    count_q = (
        select(func.count())
        .select_from(Pageview)
        .where(Pageview.site_id == maker_id, Pageview.created_at >= since)
    )
    active = (await db.execute(count_q)).scalar() or 0

    recent_q = (
        select(Pageview)
        .where(Pageview.site_id == maker_id, Pageview.created_at >= since)
        .order_by(Pageview.created_at.desc())
        .limit(10)
    )
    rows = (await db.execute(recent_q)).scalars().all()
    now = datetime.now(timezone.utc)
    recent = [
        {
            "page": r.page,
            "source": r.source,
            "product": r.product,
            "ago": f"{int((now - r.created_at).total_seconds() // 60)}m",
        }
        for r in rows
    ]
    return {"active_visitors": active, "recent_views": recent}
