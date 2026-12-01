
import pytest
import pytest_asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from app.core.security import (
    decode_access_token,
    hash_password,
)
from app.db.base import Base
from app.models import User
from app.schemas.user import LoginRequest
from app.services.auth_service import authenticate_user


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


@pytest_asyncio.fixture
async def test_user(db_session):
    user = User(
        full_name="Test User",
        email="test@example.com",
        password_hash=hash_password("StrongPass123"),
        is_active=True,
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    return user


@pytest.mark.asyncio
async def test_login_success(db_session, test_user):
    credentials = LoginRequest(
        email="test@example.com",
        password="StrongPass123",
    )

    token = await authenticate_user(db_session, credentials)

    assert token is not None
    assert decode_access_token(token) == test_user.id


@pytest.mark.asyncio
async def test_login_wrong_password(db_session, test_user):
    credentials = LoginRequest(
        email="test@example.com",
        password="WrongPassword123",
    )

    token = await authenticate_user(db_session, credentials)

    assert token is None


@pytest.mark.asyncio
async def test_login_unknown_email(db_session):
    credentials = LoginRequest(
        email="unknown@example.com",
        password="StrongPass123",
    )

    token = await authenticate_user(db_session, credentials)

    assert token is None


@pytest.mark.asyncio
async def test_login_inactive_user(db_session, test_user):
    user = await db_session.scalar(
        select(User).where(
            User.email == "test@example.com"
        )
    )

    user.is_active = False
    await db_session.commit()

    credentials = LoginRequest(
        email="test@example.com",
        password="StrongPass123",
    )

    token = await authenticate_user(db_session, credentials)

    assert token is None
