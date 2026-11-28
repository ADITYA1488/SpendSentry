from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Provide one database session per API request.

    The session is automatically closed after the request.
    """
    async with AsyncSessionLocal() as session:
        yield session