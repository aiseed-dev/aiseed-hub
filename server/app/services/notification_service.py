import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.follow import Follow
from app.models.follower import Follower

logger = logging.getLogger(__name__)


async def send_push_to_followers(db: AsyncSession, maker_id: str, title: str, body: str, url: str | None = None) -> int:
    """Send push notification to all followers of a maker.

    Returns the number of notifications sent.
    """
    # Get all followers with FCM tokens
    q = (
        select(Follower.fcm_token)
        .join(Follow, Follow.follower_id == Follower.follower_id)
        .where(Follow.maker_id == maker_id, Follower.fcm_token.isnot(None))
    )
    result = await db.execute(q)
    tokens = [row[0] for row in result.all()]

    if not tokens:
        return 0

    # In production, use firebase_admin.messaging to send batch notifications
    # For now, log the intent
    logger.info("Sending push to %d followers of %s: %s", len(tokens), maker_id, title)

    # TODO: Implement actual FCM sending
    # from firebase_admin import messaging
    # message = messaging.MulticastMessage(
    #     notification=messaging.Notification(title=title, body=body),
    #     data={"url": url} if url else None,
    #     tokens=tokens,
    # )
    # response = messaging.send_each_for_multicast(message)

    return len(tokens)
