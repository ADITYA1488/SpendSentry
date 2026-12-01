
import pytest
import pytest_asyncio

from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from app.api.deps import get_db
from app.core.security import (
    hash_password,
    decode_access_token,
    create_access_token,
)
from app.db.base import Base
from app.main import app
from app.models import User

from sqlalchemy import select
from app.models import User
@pytest_asyncio.fixture
async def client():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:"
    )

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest_asyncio.fixture
async def test_user(client):
    async for session in app.dependency_overrides[get_db]():
        user = User(
            full_name="Test User",
            email="test@example.com",
            password_hash=hash_password("StrongPass123"),
            is_active=True,
        )

        session.add(user)
        await session.commit()
        await session.refresh(user)

        return user


@pytest.mark.asyncio
async def test_login_success(client, test_user):
    response = await client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["token_type"] == "bearer"
    assert data["access_token"]

    assert decode_access_token(data["access_token"]) == test_user.id


@pytest.mark.asyncio
async def test_login_wrong_password(client, test_user):
    response = await client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


@pytest.mark.asyncio
async def test_login_unknown_email(client):
    response = await client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 401




@pytest.mark.asyncio
async def test_login_inactive_user(client, test_user):
    async for session in app.dependency_overrides[get_db]():
        user = await session.scalar(
            select(User).where(
                User.email == "test@example.com"
            )
        )

        user.is_active = False
        await session.commit()
        break

    response = await client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_my_profile_success(client, test_user):
    login_response = await client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "StrongPass123",
        },
    )

    token = login_response.json()["access_token"]

    response = await client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == test_user.id
    assert data["full_name"] == "Test User"
    assert data["email"] == "test@example.com"
    assert data["is_active"] is True

    # Password hashes must never be exposed.
    assert "password_hash" not in data
    assert "password" not in data


@pytest.mark.asyncio
async def test_get_my_profile_without_token(client):
    response = await client.get("/auth/me")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_my_profile_with_invalid_token(client):
    response = await client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_my_profile_with_inactive_user(client, test_user):
    token = create_access_token(subject=test_user.id)

    async for session in app.dependency_overrides[get_db]():
        user = await session.scalar(
            select(User).where(User.email == "test@example.com")
        )

        user.is_active = False
        await session.commit()
        break

    response = await client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
