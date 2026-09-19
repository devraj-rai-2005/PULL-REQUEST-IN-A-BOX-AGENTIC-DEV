from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from backend.config.settings import get_settings

settings = get_settings()

# Ensure we have a valid URL even if .env is empty during pytest collection
db_url = settings.DATABASE_URL if settings.DATABASE_URL else "postgresql+asyncpg://postgres:postgres@localhost:5432/prinabox"
# Strip accidental literal quotes from .env parsing on Windows
db_url = db_url.strip("\"'") 

engine = create_async_engine(
    db_url,
    echo=settings.DEBUG,
    pool_size=10,
    max_overflow=20,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

class Base(DeclarativeBase):
    pass

async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency injector yielding database session instances."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()