
import pytest
import pytest_asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from app.core.security import verify_password
from app.db.base import Base
from app.models.user import User
from app.schemas.user import UserCreate
from app.services.user_service import create_user


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:"
    )

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_create_user_stores_hashed_password(db_session):
    user_data = UserCreate(
        full_name="Test User",
        email="test@example.com",
        password="StrongPass123",
    )

    user = await create_user(db_session, user_data)

    assert user.email == "test@example.com"
    assert user.password_hash != "StrongPass123"
    assert user.password_hash.startswith("$argon2id$")
    assert verify_password("StrongPass123", user.password_hash)


@pytest.mark.asyncio
async def test_create_user_rejects_duplicate_email(db_session):
    user_data = UserCreate(
        full_name="Test User",
        email="test@example.com",
        password="StrongPass123",
    )

    await create_user(db_session, user_data)

    with pytest.raises(ValueError, match="already exists"):
        await create_user(db_session, user_data)


@pytest.mark.asyncio
async def test_create_user_normalizes_email(db_session):
    user_data = UserCreate(
        full_name="Test User",
        email="TEST@EXAMPLE.COM",
        password="StrongPass123",
    )

    user = await create_user(db_session, user_data)

    assert user.email == "test@example.com"
