import bcrypt

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_maker
from app.models.blog_post import BlogPost
from app.models.event import Event
from app.models.maker import Maker
from app.models.product import Product
from app.services.auth_service import generate_site_token

router = APIRouter(prefix="/sites")


# --- Maker Registration ---


class RegisterRequest(BaseModel):
    site_url: str
    name: str
    description: str | None = None
    region: str | None = None
    category: str | None = None
    language: str = "ja"


@router.post("/register")
async def register_site(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Register a new maker and issue a site token.

    Called once from aiseed web creator during initial setup.
    Returns the plaintext site_token (only shown once).
    """
    # Check if site_url already registered
    existing = await db.execute(select(Maker).where(Maker.site_url == body.site_url))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail={
            "ok": False, "error": {"code": "ALREADY_EXISTS", "message": "このサイトは既に登録されています"}
        })

    import secrets
    maker_id = f"m_{secrets.token_hex(8)}"
    plaintext_token = generate_site_token(maker_id)
    hashed_token = bcrypt.hashpw(plaintext_token.encode(), bcrypt.gensalt()).decode()

    maker = Maker(
        maker_id=maker_id,
        site_url=body.site_url,
        site_token=hashed_token,
        name=body.name,
        description=body.description,
        region=body.region,
        category=body.category,
        language=body.language,
    )
    db.add(maker)
    await db.commit()

    return {
        "ok": True,
        "maker_id": maker_id,
        "site_token": plaintext_token,
    }


@router.post("/reissue-token")
async def reissue_site_token(
    maker: Maker = Depends(get_current_maker),
    db: AsyncSession = Depends(get_db),
):
    """Reissue a new site token (invalidates the old one).

    Requires current valid site_token for authentication.
    """
    plaintext_token = generate_site_token(maker.maker_id)
    hashed_token = bcrypt.hashpw(plaintext_token.encode(), bcrypt.gensalt()).decode()
    maker.site_token = hashed_token
    await db.commit()

    return {
        "ok": True,
        "maker_id": maker.maker_id,
        "site_token": plaintext_token,
    }


# --- Site Sync (moved from /makers/sync to /sites/sync per design doc) ---


class SyncSite(BaseModel):
    name: str
    url: str
    description: str | None = None
    region: str | None = None
    category: str | None = None
    language: str = "ja"


class SyncProduct(BaseModel):
    id: str
    name: str
    description: str | None = None
    price: str | None = None
    season: str | None = None
    thumbnail: str | None = None


class SyncRequest(BaseModel):
    site: SyncSite
    products: list[SyncProduct] = []
    events: list[dict] = []
    blog: list[dict] = []


@router.post("/sync", status_code=200, tags=["maker"])
async def sync_site(
    body: SyncRequest,
    maker: Maker = Depends(get_current_maker),
    db: AsyncSession = Depends(get_db),
):
    """Sync site data from aiseed web creator.

    Uses a savepoint so partial failures roll back cleanly.
    """
    async with db.begin_nested():
        # Update maker info
        maker.name = body.site.name
        maker.site_url = body.site.url
        maker.description = body.site.description
        maker.region = body.site.region
        maker.category = body.site.category
        maker.language = body.site.language

        # Sync products: delete existing, insert new
        await db.execute(delete(Product).where(Product.maker_id == maker.maker_id))
        for i, p in enumerate(body.products):
            db.add(Product(
                maker_id=maker.maker_id,
                product_id=p.id,
                name=p.name,
                description=p.description,
                price=p.price,
                season=p.season,
                thumbnail=p.thumbnail,
                sort_order=i,
            ))

        # Sync events
        await db.execute(delete(Event).where(Event.maker_id == maker.maker_id))
        for ev in body.events:
            db.add(Event(
                maker_id=maker.maker_id,
                title=ev.get("title", ""),
                description=ev.get("description"),
                event_date=ev.get("date"),
                url=ev.get("url"),
                thumbnail=ev.get("thumbnail"),
            ))

        # Sync blog posts
        await db.execute(delete(BlogPost).where(BlogPost.maker_id == maker.maker_id))
        for post in body.blog:
            db.add(BlogPost(
                maker_id=maker.maker_id,
                title=post.get("title", ""),
                excerpt=post.get("excerpt"),
                url=post.get("url", ""),
                thumbnail=post.get("thumbnail"),
                published_at=post.get("published_at"),
            ))

    await db.commit()

    return {
        "ok": True,
        "maker_id": maker.maker_id,
        "synced": {
            "products": len(body.products),
            "events": len(body.events),
            "blog": len(body.blog),
        },
    }
