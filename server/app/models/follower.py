from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Follower(Base):
    __tablename__ = "followers"

    follower_id: Mapped[str] = mapped_column(String, primary_key=True)
    auth_provider: Mapped[str] = mapped_column(String, nullable=False)  # "google" / "apple"
    auth_sub: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    display_name: Mapped[str | None] = mapped_column(String)
    avatar_url: Mapped[str | None] = mapped_column(String)
    device_token: Mapped[str | None] = mapped_column(String)
    os_type: Mapped[str | None] = mapped_column(String)  # "ios" / "android"
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
