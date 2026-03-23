from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine
from app.models.base import Base
from app.routes import analytics, auth, discover, feed, follow, makers, notify, ping, qr


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (use alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="aiseed hub API",
    version="0.1.0",
    description="aiseed web creator で作られたサイトの作り手を応援するプラットフォーム",
    lifespan=lifespan,
)

# CORS - allow all origins for analytics beacon (a.js)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_allow_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(ping.router, prefix="/api/v1", tags=["public"])
app.include_router(analytics.router, prefix="/api/v1", tags=["analytics"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(makers.router, prefix="/api/v1", tags=["makers"])
app.include_router(follow.router, prefix="/api/v1", tags=["follow"])
app.include_router(feed.router, prefix="/api/v1", tags=["feed"])
app.include_router(discover.router, prefix="/api/v1", tags=["discover"])
app.include_router(qr.router, prefix="/api/v1", tags=["qr"])
app.include_router(notify.router, prefix="/api/v1", tags=["notify"])
