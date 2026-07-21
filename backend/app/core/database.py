from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

# Use asyncpg for PostgreSQL async support
db_url = settings.DATABASE_URL

# Convert postgresql:// to postgresql+asyncpg://
if db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)
elif db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+asyncpg://", 1)

connect_args = {}

engine = create_async_engine(
    db_url,
    connect_args=connect_args,
    echo=False,
    pool_size=20,
    max_overflow=0,
    pool_pre_ping=True,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

class Base(DeclarativeBase):
    pass

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()

async def init_models():
    # Import all models to ensure they are registered on Base
    from app import models
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
