from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Maker(Base):
    __tablename__ = "makers"

    maker_id: Mapped[str] = mapped_column(String, primary_key=True)
    site_url: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    site_token: Mapped[str] = mapped_column(String, nullable=False)  # bcrypt hash
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String)
    avatar_url: Mapped[str | None] = mapped_column(String)
    region: Mapped[str | None] = mapped_column(String)
    category: Mapped[str | None] = mapped_column(String)
    language: Mapped[str] = mapped_column(String, default="ja")
    listing: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    products = relationship("Product", back_populates="maker", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="maker", cascade="all, delete-orphan")
    blog_posts = relationship("BlogPost", back_populates="maker", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="maker", cascade="all, delete-orphan")
