from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Site(Base):
    __tablename__ = "sites"

    maker_id: Mapped[str] = mapped_column(
        String, ForeignKey("makers.maker_id", ondelete="CASCADE"), primary_key=True
    )
    follower_id: Mapped[str] = mapped_column(
        String, ForeignKey("followers.follower_id", ondelete="CASCADE"), nullable=False
    )
    template: Mapped[str] = mapped_column(String, nullable=False)
    style: Mapped[str] = mapped_column(String, nullable=False)
    color_theme: Mapped[str] = mapped_column(String, nullable=False)
    site_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    site_url: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class SiteBuild(Base):
    __tablename__ = "site_builds"

    build_id: Mapped[str] = mapped_column(String, primary_key=True)
    maker_id: Mapped[str] = mapped_column(
        String, ForeignKey("makers.maker_id", ondelete="CASCADE"), nullable=False
    )
    follower_id: Mapped[str] = mapped_column(
        String, ForeignKey("followers.follower_id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String, nullable=False, default="building"
    )  # building | complete | failed
    site_url: Mapped[str | None] = mapped_column(String)
    pages: Mapped[list | None] = mapped_column(JSONB)
    error: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SiteImage(Base):
    __tablename__ = "site_images"

    image_id: Mapped[str] = mapped_column(String, primary_key=True)
    maker_id: Mapped[str] = mapped_column(
        String, ForeignKey("makers.maker_id", ondelete="CASCADE"), nullable=False
    )
    purpose: Mapped[str] = mapped_column(String, nullable=False)  # hero | gallery | item
    url: Mapped[str] = mapped_column(String, nullable=False)
    width: Mapped[int | None] = mapped_column()
    height: Mapped[int | None] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
