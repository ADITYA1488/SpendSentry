
import pytest
import pytest_asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from app.core.security import verify_password
from app.db.base import Base
from app.models import Membership, Organization, User
from app.schemas.organization import OrganizationCreate
from app.schemas.user import UserCreate
from app.services.registration_service import (
    register_organization_owner,
)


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
async def test_register_organization_owner(db_session):
    user_data = UserCreate(
        full_name="Founder",
        email="founder@example.com",
        password="StrongPass123",
    )

    organization_data = OrganizationCreate(
        name="Test Startup",
        industry="Technology",
        employee_count=25,
        base_currency="INR",
    )

    user, organization, membership = (
        await register_organization_owner(
            db_session,
            user_data,
            organization_data,
        )
    )

    assert user.id is not None
    assert organization.id is not None
    assert membership.id is not None

    assert membership.user_id == user.id
    assert membership.organization_id == organization.id
    assert membership.role == "founder_admin"

    assert verify_password(
        "StrongPass123",
        user.password_hash,
    )


@pytest.mark.asyncio
async def test_registration_rejects_duplicate_email(db_session):
    user_data = UserCreate(
        full_name="Founder",
        email="founder@example.com",
        password="StrongPass123",
    )

    organization_data = OrganizationCreate(
        name="First Startup",
    )

    await register_organization_owner(
        db_session,
        user_data,
        organization_data,
    )

    with pytest.raises(ValueError, match="already exists"):
        await register_organization_owner(
            db_session,
            user_data,
            OrganizationCreate(name="Second Startup"),
        )

    organizations = await db_session.scalars(
        select(Organization)
    )

    assert len(list(organizations)) == 1


@pytest.mark.asyncio
async def test_registration_creates_exactly_one_membership(
    db_session,
):
    user_data = UserCreate(
        full_name="Founder",
        email="founder@example.com",
        password="StrongPass123",
    )

    organization_data = OrganizationCreate(
        name="Test Startup",
    )

    await register_organization_owner(
        db_session,
        user_data,
        organization_data,
    )

    memberships = await db_session.scalars(
        select(Membership)
    )

    assert len(list(memberships)) == 1


@pytest.mark.asyncio
async def test_registration_rolls_back_on_failure(db_session):
    user_data = UserCreate(
        full_name="Founder",
        email="rollback@example.com",
        password="StrongPass123",
    )

    organization_data = OrganizationCreate(
        name="Rollback Startup",
    )

    # Force a database failure when inserting the membership.
    from sqlalchemy import event

    @event.listens_for(
        db_session.sync_session,
        "before_flush",
    )
    def fail_membership_insert(session, flush_context, instances):
        if any(
            isinstance(obj, Membership)
            for obj in session.new
        ):
            raise RuntimeError("Simulated membership failure")

    with pytest.raises(
        RuntimeError,
        match="Simulated membership failure",
    ):
        await register_organization_owner(
            db_session,
            user_data,
            organization_data,
        )

    # The transaction must leave no partial records.
    users = await db_session.scalars(select(User))
    organizations = await db_session.scalars(select(Organization))
    memberships = await db_session.scalars(select(Membership))

    assert list(users) == []
    assert list(organizations) == []
    assert list(memberships) == []
