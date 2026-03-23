from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.config import settings
from app.database import engine
from app.models.base import Base
from app.routes import analytics, auth, discover, feed, follow, makers, notify, ping, qr, site_builder, sites


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (use alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


# Rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="aiseed hub API",
    version="0.1.0",
    description="AI と一緒にホームページを作る aiseed web cowork の作り手を応援するプラットフォーム",
    lifespan=lifespan,
)

app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    retry_after = getattr(exc, "retry_after", 60)
    return JSONResponse(
        status_code=429,
        content={"ok": False, "error": {"code": "RATE_LIMITED", "message": "リクエストが多すぎます。しばらくお待ちください"}},
        headers={"Retry-After": str(retry_after)},
    )


# CORS - allow all origins for analytics beacon (a.js), but no credentials with wildcard
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_allow_origin],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(ping.router, prefix="/api/v1", tags=["public"])
app.include_router(analytics.router, prefix="/api/v1", tags=["analytics"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(sites.router, prefix="/api/v1", tags=["sites"])
app.include_router(makers.router, prefix="/api/v1", tags=["makers"])
app.include_router(follow.router, prefix="/api/v1", tags=["follow"])
app.include_router(feed.router, prefix="/api/v1", tags=["feed"])
app.include_router(discover.router, prefix="/api/v1", tags=["discover"])
app.include_router(qr.router, prefix="/api/v1", tags=["qr"])
app.include_router(notify.router, prefix="/api/v1", tags=["notify"])
app.include_router(site_builder.router, prefix="/api/v1", tags=["site-builder"])
