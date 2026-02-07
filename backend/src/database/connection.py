"""
Database connection module for AI Agent & MCP Tooling feature.
"""

import os
from typing import AsyncGenerator

from sqlmodel import create_engine, Session
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./test.db")
DATABASE_URL_ASYNC = os.getenv("DATABASE_URL_ASYNC")

if not DATABASE_URL_ASYNC:
    # For async operations - ensure we're using an async-compatible URL
    if DATABASE_URL.startswith("postgresql://"):
        # Convert to async-compatible postgresql+asyncpg format
        DATABASE_URL_ASYNC = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
    elif DATABASE_URL.startswith("postgresql+asyncpg://"):
        DATABASE_URL_ASYNC = DATABASE_URL
    else:
        # For SQLite, try to upgrade to aiosqlite if possible, otherwise keep as-is (which might fail for async_engine)
        if DATABASE_URL.startswith("sqlite://"):
             DATABASE_URL_ASYNC = DATABASE_URL.replace("sqlite://", "sqlite+aiosqlite://")
        else:
             DATABASE_URL_ASYNC = DATABASE_URL

# For async operations
async_engine = create_async_engine(DATABASE_URL_ASYNC)
AsyncSessionLocal = async_sessionmaker(
    autocommit=False, autoflush=False, bind=async_engine, class_=AsyncSession
)

# For sync operations (if needed) - use the original URL without asyncpg
DATABASE_URL_SYNC = DATABASE_URL_ASYNC.replace("postgresql+asyncpg://", "postgresql://") if "postgresql+asyncpg://" in DATABASE_URL_ASYNC else DATABASE_URL_ASYNC
sync_engine = create_engine(DATABASE_URL_SYNC)

def get_sync_session():
    """
    Get a synchronous database session.
    """
    with Session(sync_engine) as session:
        yield session


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get an asynchronous database session.

    Yields:
        AsyncSession: Database session for async operations
    """
    async with AsyncSessionLocal() as session:
        yield session