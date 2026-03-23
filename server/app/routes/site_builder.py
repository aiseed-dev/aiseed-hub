"""Site builder API routes: build, upload, templates, etc."""

import secrets

import bcrypt
import httpx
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


# --- Templates (proxy to web creator) ---


@router.get("/templates")
async def list_templates():
    """Fetch template list from web creator."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(f"{settings.web_creator_base_url}/templates")
        response.raise_for_status()
    return response.json()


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

    # TODO: Upload webp_data to Cloudflare R2 and get actual URL
    # For now, store locally and use a placeholder URL
    image_url = f"https://assets.aiseed.jp/uploads/{maker_id}/{image_id}.webp"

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
