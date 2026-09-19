from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.cors import CORSMiddleware

from backend.api.router import api_router
from backend.config.settings import get_settings
from backend.core.logging import configure_logger, logger
from backend.database.session import Base, engine
from backend.security.rate_limiter import TokenBucketRateLimiter

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logger()
    logger.info("Initializing database schema")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    logger.info("Closing database connections")
    await engine.dispose()


app = FastAPI(
    title="PR-in-a-Box Engine API",
    version="0.1.0",
    description="Autonomous Multi-Agent Feature Builder powered by AutoGen & Docker Sandboxes",
    lifespan=lifespan,
)

# 1. CORS Middleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Token Bucket Rate Limiting (5 requests/sec, burst up to 10)
app.add_middleware(TokenBucketRateLimiter, rate=5.0, capacity=10.0)

app.include_router(api_router, prefix="/api/v1")


@app.get("/healthz", tags=["System"])
async def health_check():
    return {"status": "ok", "environment": settings.ENVIRONMENT}