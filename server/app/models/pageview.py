from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Pageview(Base):
    __tablename__ = "pageviews"
    __table_args__ = (Index("idx_pageviews_site", "site_id", "created_at"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    site_id: Mapped[str] = mapped_column(String, nullable=False)
    page: Mapped[str] = mapped_column(String, nullable=False)
    source: Mapped[str | None] = mapped_column(String)  # qr / direct / search / sns
    product: Mapped[str | None] = mapped_column(String)
    screen_w: Mapped[int | None] = mapped_column(Integer)
    vid: Mapped[str | None] = mapped_column(String)  # anonymous session-scoped visitor id
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
