from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_maker
from app.models.maker import Maker
from app.models.notification import Notification
from app.services.notification_service import send_push_to_followers

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class NotifyRequest(BaseModel):
    title: str
    body: str | None = None
    url: str | None = None
    thumbnail: str | None = None


@router.post("/makers/{maker_id}/notify")
@limiter.limit("10/day")
async def notify_followers(
    request: Request,
    maker_id: str,
    body: NotifyRequest,
    maker: Maker = Depends(get_current_maker),
    db: AsyncSession = Depends(get_db),
):
    """Send a push notification to all followers."""
    if maker.maker_id != maker_id:
        raise HTTPException(status_code=403, detail={
            "ok": False, "error": {"code": "FORBIDDEN", "message": "権限がありません"}
        })

    # Save notification record
    notification = Notification(
        maker_id=maker_id,
        title=body.title,
        body=body.body,
        url=body.url,
        thumbnail=body.thumbnail,
    )
    db.add(notification)
    await db.commit()

    # Send push notifications
    sent = await send_push_to_followers(db, maker_id, body.title, body.body or "", body.url)

    return {"ok": True, "sent": sent}
