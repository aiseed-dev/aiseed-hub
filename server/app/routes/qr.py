import io
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import qrcode
import qrcode.image.svg

from app.database import get_db
from app.models.maker import Maker

router = APIRouter(prefix="/qr")


@router.get("/{maker_id}")
async def generate_qr(
    maker_id: str,
    p: str | None = Query(None, description="商品ID"),
    size: int = Query(512, ge=64, le=2048),
    format: str = Query("png", pattern="^(png|svg)$"),
    db: AsyncSession = Depends(get_db),
):
    """Generate a QR code image for a maker's site."""
    result = await db.execute(select(Maker).where(Maker.maker_id == maker_id))
    maker = result.scalar_one_or_none()
    if not maker:
        raise HTTPException(status_code=404, detail={
            "ok": False, "error": {"code": "NOT_FOUND", "message": "作り手が見つかりません"}
        })

    # Build URL: points directly to the maker's site
    params = {"ref": "qr"}
    if p:
        params["p"] = p
    url = f"{maker.site_url}/?{urlencode(params)}"

    if format == "svg":
        factory = qrcode.image.svg.SvgPathImage
        img = qrcode.make(url, image_factory=factory, box_size=size // 21)
        buf = io.BytesIO()
        img.save(buf)
        return Response(content=buf.getvalue(), media_type="image/svg+xml")
    else:
        img = qrcode.make(url, box_size=max(1, size // 21))
        img = img.resize((size, size))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return Response(content=buf.getvalue(), media_type="image/png")
