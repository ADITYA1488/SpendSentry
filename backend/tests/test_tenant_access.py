import pytest
import pytest_asyncio

from fastapi import Depends, FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.deps import get_current_membership, get_db, require_roles
from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.models import Membership, Organization, User


api_app = FastAPI()


@api_app.get("/tenant")
async def tenant_endpoint(
    membership: Membership = Depends(get_current_membership),
):
    return {
        "organization_id": membership.organization_id,
        "user_id": membership.user_id,
        "role": membership.role,
    }


@api_app.get("/finance")
async def finance_endpoint(
    membership: Membership = Depends(
        require_roles("founder_admin", "finance_manager")
    ),
):
    return {"role": membership.role}

@pytest_asyncio.fixture
async def tenant_environment():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async def override_get_db():
        async with session_factory() as session:
            yield session

    api_app.dependency_overrides[get_db] = override_get_db

    async with session_factory() as session:
        user = User(
            full_name="Tenant Test User",
            email="tenant@example.com",
            password_hash=hash_password("StrongPass123"),
            is_active=True,
        )

        organization = Organization(name="Organization A")
        foreign_organization = Organization(name="Organization B")

        session.add_all([user, organization, foreign_organization])
        await session.flush()

        membership = Membership(
            user_id=user.id,
            organization_id=organization.id,
            role="founder_admin",
        )

        session.add(membership)
        await session.commit()

        user_id = user.id
        organization_id = organization.id
        foreign_organization_id = foreign_organization.id

    token = create_access_token(subject=user_id)

    async with AsyncClient(
            transport=ASGITransport(app=api_app),
            base_url="http://test",
    ) as client:
        yield client, token, organization_id, foreign_organization_id

    api_app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_valid_organization_membership(tenant_environment):
    client, token, organization_id, _ = tenant_environment

    response = await client.get(
        "/tenant",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Organization-ID": organization_id,
        },
    )

    assert response.status_code == 200
    assert response.json()["organization_id"] == organization_id
    assert response.json()["role"] == "founder_admin"


@pytest.mark.asyncio
async def test_missing_organization_header(tenant_environment):
    client, token, _, _ = tenant_environment

    response = await client.get(
        "/tenant",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "X-Organization-ID header is required."
    )


@pytest.mark.asyncio
async def test_foreign_organization_access_denied(tenant_environment):
    client, token, _, foreign_organization_id = tenant_environment

    response = await client.get(
        "/tenant",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Organization-ID": foreign_organization_id,
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You do not have access to this organization."
    )

@pytest.mark.asyncio
async def test_authorized_role_allowed(tenant_environment):
    client, token, organization_id, _ = tenant_environment

    response = await client.get(
        "/finance",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Organization-ID": organization_id,
        },
    )

    assert response.status_code == 200
    assert response.json()["role"] == "founder_admin"


@pytest.mark.asyncio
async def test_unauthorized_role_denied(tenant_environment):
    client, token, organization_id, _ = tenant_environment

    # Change the user's membership role to viewer.
    async for session in api_app.dependency_overrides[get_db]():
        membership = await session.scalar(
            select(Membership).where(
                Membership.organization_id == organization_id
            )
        )
        membership.role = "viewer"
        await session.commit()
        break

    response = await client.get(
        "/finance",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Organization-ID": organization_id,
        },
    )

    assert response.status_code == 403