from app.db.base import Base
from app.db.session import engine

# Import models so SQLAlchemy registers their metadata.
from app.models import (
    Organization,
    User,
    Membership,
    Department,
)


async def init_db():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def close_db():
    await engine.dispose()