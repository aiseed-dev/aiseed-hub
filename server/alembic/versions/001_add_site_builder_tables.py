"""add site builder tables

Revision ID: 001_site_builder
Revises:
Create Date: 2026-03-23
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision = "001_site_builder"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sites",
        sa.Column("maker_id", sa.String(), sa.ForeignKey("makers.maker_id", ondelete="CASCADE"), primary_key=True),
        sa.Column("follower_id", sa.String(), sa.ForeignKey("followers.follower_id", ondelete="CASCADE"), nullable=False),
        sa.Column("template", sa.String(), nullable=False),
        sa.Column("style", sa.String(), nullable=False),
        sa.Column("color_theme", sa.String(), nullable=False),
        sa.Column("site_data", JSONB(), nullable=False),
        sa.Column("site_url", sa.String()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "site_builds",
        sa.Column("build_id", sa.String(), primary_key=True),
        sa.Column("maker_id", sa.String(), sa.ForeignKey("makers.maker_id", ondelete="CASCADE"), nullable=False),
        sa.Column("follower_id", sa.String(), sa.ForeignKey("followers.follower_id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="building"),
        sa.Column("site_url", sa.String()),
        sa.Column("pages", JSONB()),
        sa.Column("error", sa.String()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
    )

    op.create_table(
        "site_images",
        sa.Column("image_id", sa.String(), primary_key=True),
        sa.Column("maker_id", sa.String(), sa.ForeignKey("makers.maker_id", ondelete="CASCADE"), nullable=False),
        sa.Column("purpose", sa.String(), nullable=False),
        sa.Column("url", sa.String(), nullable=False),
        sa.Column("width", sa.Integer()),
        sa.Column("height", sa.Integer()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("site_images")
    op.drop_table("site_builds")
    op.drop_table("sites")
