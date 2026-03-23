"""Site builder API routes: build, upload, templates, etc."""

import secrets
from pathlib import Path

import bcrypt
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.middleware.auth import get_current_follower
from app.models.follower import Follower
from app.models.maker import Maker
from app.models.site import Site, SiteBuild, SiteImage
from app.services.auth_service import generate_site_token
from app.services.image_service import generate_image_id, process_image
from app.services.site_builder_service import generate_build_id, run_build

router = APIRouter(prefix="/sites")


# --- Templates ---


TEMPLATES = [
    {
        "id": "organic-farming",
        "name": "農園・直売所",
        "icon": "🌿",
        "description": "有機農業・農園の直売所サイト",
        "styles": [
            {"id": "natural", "name": "ナチュラル"},
            {"id": "modern", "name": "モダン"},
            {"id": "retro", "name": "レトロ"},
        ],
        "color_themes": [
            {"id": "earth", "name": "アースカラー"},
            {"id": "green", "name": "グリーン"},
            {"id": "blue", "name": "ブルー"},
        ],
        "fields": [
            {"key": "name", "label": "農園名", "required": True},
            {"key": "description", "label": "紹介文", "required": True},
            {"key": "region", "label": "地域", "required": True},
        ],
        "item_fields": [
            {"key": "name", "label": "商品名"},
            {"key": "price", "label": "価格"},
            {"key": "description", "label": "説明"},
        ],
    },
    {
        "id": "natural-farming",
        "name": "自然農法の暮らし",
        "icon": "🌾",
        "description": "自給的な暮らしの記録・発信サイト",
        "styles": [
            {"id": "wabi", "name": "侘び"},
            {"id": "satoyama", "name": "里山"},
            {"id": "earth", "name": "大地"},
        ],
        "color_themes": [
            {"id": "kinari", "name": "生成り"},
            {"id": "soil", "name": "土色"},
            {"id": "moss", "name": "苔色"},
        ],
        "fields": [
            {"key": "name", "label": "サイト名", "required": True},
            {"key": "description", "label": "暮らしの想い", "required": True},
            {"key": "region", "label": "地域", "required": True},
            {"key": "philosophy", "label": "自然農法について", "required": False},
        ],
        "item_fields": [
            {"key": "name", "label": "育てているもの"},
            {"key": "season", "label": "旬の時期"},
            {"key": "description", "label": "ひとこと"},
        ],
    },
    {
        "id": "cafe",
        "name": "カフェ・飲食店",
        "icon": "☕",
        "description": "カフェ・レストランのサイト",
        "styles": [
            {"id": "warm", "name": "ウォーム"},
            {"id": "minimal", "name": "ミニマル"},
            {"id": "retro", "name": "レトロ"},
        ],
        "color_themes": [
            {"id": "brown", "name": "ブラウン"},
            {"id": "cream", "name": "クリーム"},
            {"id": "green", "name": "グリーン"},
        ],
        "fields": [
            {"key": "name", "label": "店名", "required": True},
            {"key": "description", "label": "紹介文", "required": True},
            {"key": "region", "label": "地域", "required": True},
        ],
        "item_fields": [
            {"key": "name", "label": "メニュー名"},
            {"key": "price", "label": "価格"},
            {"key": "description", "label": "説明"},
        ],
    },
    {
        "id": "bakery",
        "name": "パン・焼き菓子",
        "icon": "🍞",
        "description": "パン屋・焼き菓子工房のサイト",
        "styles": [
            {"id": "warm", "name": "ウォーム"},
            {"id": "natural", "name": "ナチュラル"},
            {"id": "retro", "name": "レトロ"},
        ],
        "color_themes": [
            {"id": "wheat", "name": "小麦色"},
            {"id": "brown", "name": "ブラウン"},
            {"id": "cream", "name": "クリーム"},
        ],
        "fields": [
            {"key": "name", "label": "店名・工房名", "required": True},
            {"key": "description", "label": "紹介文", "required": True},
            {"key": "region", "label": "地域", "required": True},
        ],
        "item_fields": [
            {"key": "name", "label": "商品名"},
            {"key": "price", "label": "価格"},
            {"key": "description", "label": "説明"},
        ],
    },
    {
        "id": "pottery",
        "name": "陶芸・クラフト",
        "icon": "🏺",
        "description": "陶芸・木工・手工芸の工房サイト",
        "styles": [
            {"id": "wabi", "name": "侘び"},
            {"id": "modern", "name": "モダン"},
            {"id": "natural", "name": "ナチュラル"},
        ],
        "color_themes": [
            {"id": "clay", "name": "土色"},
            {"id": "ash", "name": "灰色"},
            {"id": "indigo", "name": "藍色"},
        ],
        "fields": [
            {"key": "name", "label": "工房名", "required": True},
            {"key": "description", "label": "紹介文", "required": True},
            {"key": "region", "label": "地域", "required": True},
            {"key": "philosophy", "label": "ものづくりへの想い", "required": False},
        ],
        "item_fields": [
            {"key": "name", "label": "作品名"},
            {"key": "price", "label": "価格"},
            {"key": "description", "label": "説明"},
        ],
    },
    {
        "id": "honey-herbs",
        "name": "養蜂・ハーブ",
        "icon": "🍯",
        "description": "養蜂・ハーブ園・蒸留所のサイト",
        "styles": [
            {"id": "natural", "name": "ナチュラル"},
            {"id": "botanical", "name": "ボタニカル"},
            {"id": "retro", "name": "レトロ"},
        ],
        "color_themes": [
            {"id": "honey", "name": "はちみつ色"},
            {"id": "herb", "name": "ハーブグリーン"},
            {"id": "lavender", "name": "ラベンダー"},
        ],
        "fields": [
            {"key": "name", "label": "園名・屋号", "required": True},
            {"key": "description", "label": "紹介文", "required": True},
            {"key": "region", "label": "地域", "required": True},
        ],
        "item_fields": [
            {"key": "name", "label": "商品名"},
            {"key": "price", "label": "価格"},
            {"key": "description", "label": "説明"},
        ],
    },
    {
        "id": "workshop",
        "name": "体験教室・ワークショップ",
        "icon": "🧵",
        "description": "手仕事の体験教室・ものづくりワークショップ",
        "styles": [
            {"id": "casual", "name": "カジュアル"},
            {"id": "warm", "name": "ウォーム"},
            {"id": "minimal", "name": "ミニマル"},
        ],
        "color_themes": [
            {"id": "orange", "name": "オレンジ"},
            {"id": "green", "name": "グリーン"},
            {"id": "wood", "name": "ウッド"},
        ],
        "fields": [
            {"key": "name", "label": "教室名", "required": True},
            {"key": "description", "label": "紹介文", "required": True},
            {"key": "region", "label": "地域", "required": True},
        ],
        "item_fields": [
            {"key": "name", "label": "体験メニュー"},
            {"key": "price", "label": "料金"},
            {"key": "description", "label": "説明"},
        ],
    },
    {
        "id": "minpaku",
        "name": "民泊・ゲストハウス",
        "icon": "🏡",
        "description": "古民家民泊・ゲストハウスのサイト",
        "styles": [
            {"id": "kominka", "name": "古民家"},
            {"id": "modern", "name": "モダン"},
            {"id": "natural", "name": "ナチュラル"},
        ],
        "color_themes": [
            {"id": "wood", "name": "ウッド"},
            {"id": "tatami", "name": "畳色"},
            {"id": "indigo", "name": "藍色"},
        ],
        "fields": [
            {"key": "name", "label": "宿名", "required": True},
            {"key": "description", "label": "紹介文", "required": True},
            {"key": "region", "label": "地域", "required": True},
            {"key": "access", "label": "アクセス", "required": False},
            {"key": "capacity", "label": "定員", "required": False},
        ],
        "item_fields": [
            {"key": "name", "label": "部屋・プラン名"},
            {"key": "price", "label": "料金（1泊）"},
            {"key": "description", "label": "説明"},
        ],
    },
]


@router.get("/templates")
async def list_templates():
    return {"templates": TEMPLATES}


# --- Build ---


class BuildRequest(BaseModel):
    maker_id: str
    template: str
    style: str
    color_theme: str
    data: dict
    images: list[str] = []


@router.post("/build")
async def build_site(
    body: BuildRequest,
    background_tasks: BackgroundTasks,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Start async site build. Returns build_id immediately."""
    # Check 1-user-1-site constraint
    existing_site = await db.execute(
        select(Site).where(Site.follower_id == follower.follower_id)
    )
    existing = existing_site.scalar_one_or_none()
    if existing and existing.maker_id != body.maker_id:
        raise HTTPException(status_code=409, detail={
            "ok": False,
            "error": {
                "code": "SITE_LIMIT",
                "message": "1ユーザーにつき1サイトまで作成できます。PC 版 web creator への移行をご検討ください。",
            },
        })

    # Create or find maker for this site
    maker = await db.get(Maker, body.maker_id)
    if not maker:
        # Auto-create maker entry for hub-app sites
        plaintext_token = generate_site_token(body.maker_id)
        hashed_token = bcrypt.hashpw(plaintext_token.encode(), bcrypt.gensalt()).decode()
        site_url = f"https://sites.aiseed.jp/{body.maker_id}/"
        maker = Maker(
            maker_id=body.maker_id,
            site_url=site_url,
            site_token=hashed_token,
            name=body.data.get("basic", {}).get("name", body.maker_id),
            description=body.data.get("basic", {}).get("description"),
            region=body.data.get("basic", {}).get("region"),
            category=body.data.get("basic", {}).get("category"),
            listing=True,
        )
        db.add(maker)

    # Create build record
    build_id = generate_build_id()
    build = SiteBuild(
        build_id=build_id,
        maker_id=body.maker_id,
        follower_id=follower.follower_id,
        status="building",
    )
    db.add(build)
    await db.commit()

    # Launch background build
    background_tasks.add_task(
        run_build,
        db,
        build_id,
        body.maker_id,
        follower.follower_id,
        body.template,
        body.style,
        body.color_theme,
        body.data,
        body.images,
    )

    return {"ok": True, "build_id": build_id, "status": "building"}


# --- Build Status ---


@router.get("/builds/{build_id}")
async def get_build_status(
    build_id: str,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Check build status (polling fallback for push notification)."""
    build = await db.get(SiteBuild, build_id)
    if not build or build.follower_id != follower.follower_id:
        raise HTTPException(status_code=404, detail={
            "ok": False,
            "error": {"code": "NOT_FOUND", "message": "ビルドが見つかりません"},
        })

    return {
        "build_id": build.build_id,
        "status": build.status,
        "site_url": build.site_url,
        "pages": build.pages,
        "error": build.error,
    }


# --- Site Data (for edit screen) ---


@router.get("/{maker_id}/data")
async def get_site_data(
    maker_id: str,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Get site data for editing."""
    site = await db.get(Site, maker_id)
    if not site or site.follower_id != follower.follower_id:
        raise HTTPException(status_code=404, detail={
            "ok": False,
            "error": {"code": "NOT_FOUND", "message": "サイトが見つかりません"},
        })

    return {
        "ok": True,
        "maker_id": site.maker_id,
        "template": site.template,
        "style": site.style,
        "color_theme": site.color_theme,
        "data": site.site_data,
        "site_url": site.site_url,
    }


# --- Update Site ---


@router.put("/{maker_id}")
async def update_site(
    maker_id: str,
    body: BuildRequest,
    background_tasks: BackgroundTasks,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Update existing site (full re-generation via Claude)."""
    site = await db.get(Site, maker_id)
    if not site or site.follower_id != follower.follower_id:
        raise HTTPException(status_code=404, detail={
            "ok": False,
            "error": {"code": "NOT_FOUND", "message": "サイトが見つかりません"},
        })

    build_id = generate_build_id()
    build = SiteBuild(
        build_id=build_id,
        maker_id=maker_id,
        follower_id=follower.follower_id,
        status="building",
    )
    db.add(build)
    await db.commit()

    background_tasks.add_task(
        run_build,
        db,
        build_id,
        maker_id,
        follower.follower_id,
        body.template,
        body.style,
        body.color_theme,
        body.data,
        body.images,
    )

    return {"ok": True, "build_id": build_id, "status": "building"}


# --- Delete Site ---


@router.delete("/{maker_id}")
async def delete_site(
    maker_id: str,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Delete a site."""
    site = await db.get(Site, maker_id)
    if not site or site.follower_id != follower.follower_id:
        raise HTTPException(status_code=404, detail={
            "ok": False,
            "error": {"code": "NOT_FOUND", "message": "サイトが見つかりません"},
        })

    await db.delete(site)
    await db.commit()
    return {"ok": True}


# --- Image Upload ---


@router.post("/images/upload")
async def upload_image(
    file: UploadFile,
    purpose: str = "gallery",
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Upload and process an image (WebP conversion, resize, EXIF strip)."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail={
            "ok": False,
            "error": {"code": "INVALID_FILE", "message": "画像ファイルを選択してください"},
        })

    data = await file.read()
    if len(data) > 10 * 1024 * 1024:  # 10MB limit
        raise HTTPException(status_code=400, detail={
            "ok": False,
            "error": {"code": "FILE_TOO_LARGE", "message": "画像は10MB以下にしてください"},
        })

    webp_data, width, height = process_image(data)

    # Find maker_id for this user
    site = await db.execute(select(Site).where(Site.follower_id == follower.follower_id))
    existing_site = site.scalar_one_or_none()
    # Use a temporary maker_id if no site yet
    maker_id = existing_site.maker_id if existing_site else f"tmp_{follower.follower_id}"

    image_id = generate_image_id()

    # Save to local filesystem (nginx serves uploads_dir)
    upload_dir = Path(settings.uploads_dir) / maker_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    (upload_dir / f"{image_id}.webp").write_bytes(webp_data)

    image_url = f"{settings.uploads_base_url}/{maker_id}/{image_id}.webp"

    image_record = SiteImage(
        image_id=image_id,
        maker_id=maker_id if existing_site else "pending",
        purpose=purpose,
        url=image_url,
        width=width,
        height=height,
    )
    db.add(image_record)
    await db.commit()

    return {
        "ok": True,
        "image_id": image_id,
        "url": image_url,
        "width": width,
        "height": height,
    }


# --- Export ---


@router.get("/{maker_id}/export")
async def export_site(
    maker_id: str,
    follower: Follower = Depends(get_current_follower),
    db: AsyncSession = Depends(get_db),
):
    """Export site data for desktop web creator import."""
    site = await db.get(Site, maker_id)
    if not site or site.follower_id != follower.follower_id:
        raise HTTPException(status_code=404, detail={
            "ok": False,
            "error": {"code": "NOT_FOUND", "message": "サイトが見つかりません"},
        })

    # Return site_data in web creator compatible format
    export_data = {
        "_aiseed": {
            "version": "1.0",
            "generator": "aiseed-hub-app",
            "template": site.template,
            "style": site.style,
            "color_theme": site.color_theme,
        },
        **site.site_data,
    }

    return {"ok": True, "site_data": export_data}
