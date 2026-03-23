import asyncio
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.follow import Follow
from app.models.follower import Follower
from app.services.apns_service import send_apns
from app.services.fcm_service import send_fcm

logger = logging.getLogger(__name__)


async def send_push_to_followers(db: AsyncSession, maker_id: str, title: str, body: str, url: str | None = None) -> int:
    """Send push notification to all followers of a maker.

    Returns the number of notifications successfully sent.
    """
    q = (
        select(Follower.device_token, Follower.os_type)
        .join(Follow, Follow.follower_id == Follower.follower_id)
        .where(Follow.maker_id == maker_id, Follower.device_token.isnot(None))
    )
    result = await db.execute(q)
    rows = result.all()

    if not rows:
        return 0

    logger.info("Sending push to %d followers of %s: %s", len(rows), maker_id, title)

    async def _send_one(device_token: str, os_type: str) -> bool:
        if os_type == "ios":
            return await send_apns(device_token, title, body, url)
        elif os_type == "android":
            return await send_fcm(device_token, title, body, url)
        return False

    tasks = [_send_one(token, os) for token, os in rows if os in ("ios", "android")]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    sent = sum(1 for r in results if r is True)

    logger.info("Push sent: %d/%d succeeded for %s", sent, len(tasks), maker_id)
    return sent


async def _send_push_to_follower(db: AsyncSession, follower_id: str, event_type: str, payload: dict) -> bool:
    """Send a push notification to a specific follower (e.g. build completion)."""
    result = await db.execute(
        select(Follower.device_token, Follower.os_type)
        .where(Follower.follower_id == follower_id, Follower.device_token.isnot(None))
    )
    row = result.one_or_none()
    if not row:
        return False

    device_token, os_type = row
    title = payload.get("title", "aiseed hub")
    body = ""
    url = None

    if event_type == "site_build_complete":
        title = "サイトが完成しました！"
        body = "タップしてサイトを確認しましょう"
        url = payload.get("site_url")
    elif event_type == "site_build_failed":
        title = "サイトの作成に失敗しました"
        body = payload.get("error", "もう一度お試しください")

    try:
        if os_type == "ios":
            return await send_apns(device_token, title, body, url)
        elif os_type == "android":
            return await send_fcm(device_token, title, body, url)
    except Exception:
        logger.exception("Failed to send push to follower %s", follower_id)
    return False
