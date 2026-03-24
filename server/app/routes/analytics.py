from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_maker
from app.models.maker import Maker
from app.models.pageview import Pageview
from app.services.analytics_service import get_realtime, get_summary

router = APIRouter(prefix="/analytics")
limiter = Limiter(key_func=get_remote_address)


class CollectPayload(BaseModel):
    s: str        # site_id
    p: str        # page path
    r: str | None = None   # referrer type
    pr: str | None = None  # product parameter
    t: int | None = None   # timestamp epoch seconds
    w: int | None = None   # screen width
    v: str | None = None   # anonymous session visitor id


@router.post("/collect", status_code=204)
@limiter.limit("60/minute")
async def collect(request: Request, payload: CollectPayload, db: AsyncSession = Depends(get_db)):
    """Receive analytics beacon from a.js."""
    pageview = Pageview(
        site_id=payload.s,
        page=payload.p,
        source=payload.r,
        product=payload.pr,
        screen_w=payload.w,
        vid=payload.v,
        created_at=datetime.fromtimestamp(payload.t, tz=timezone.utc) if payload.t else None,
    )
    db.add(pageview)
    await db.commit()
    return Response(status_code=204)


@router.get("/{maker_id}/summary")
async def analytics_summary(
    maker_id: str,
    period: str = "30d",
    maker: Maker = Depends(get_current_maker),
    db: AsyncSession = Depends(get_db),
):
    """Return analytics summary for a maker."""
    if maker.maker_id != maker_id:
        return Response(
            status_code=403,
            content='{"ok":false,"error":{"code":"FORBIDDEN","message":"権限がありません"}}',
            media_type="application/json",
        )
    days = int(period.rstrip("d")) if period.endswith("d") else 30
    data = await get_summary(db, maker_id, days)
    return {"ok": True, **data}


@router.get("/{maker_id}/realtime")
async def analytics_realtime(
    maker_id: str,
    maker: Maker = Depends(get_current_maker),
    db: AsyncSession = Depends(get_db),
):
    """Return realtime analytics for a maker."""
    if maker.maker_id != maker_id:
        return Response(
            status_code=403,
            content='{"ok":false,"error":{"code":"FORBIDDEN","message":"権限がありません"}}',
            media_type="application/json",
        )
    data = await get_realtime(db, maker_id)
    return {"ok": True, **data}
