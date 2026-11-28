import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.exc import IntegrityError

from app.db.base import Base
from app.models import Organization, User, Membership, Department


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:"
    )

    @event.listens_for(engine.sync_engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    SessionLocal = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    async with SessionLocal() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_create_organization_and_user(db_session):
    organization = Organization(
        name="SpendSentry Demo",
        employee_count=25,
        base_currency="INR",
    )

    user = User(
        full_name="Test Founder",
        email="founder@example.com",
        password_hash="test_hash",
    )

    db_session.add_all([organization, user])
    await db_session.flush()

    membership = Membership(
        organization_id=organization.id,
        user_id=user.id,
        role="founder_admin",
    )

    department = Department(
        organization_id=organization.id,
        name="Engineering",
    )

    db_session.add_all([membership, department])
    await db_session.commit()

    assert organization.id is not None
    assert user.id is not None


@pytest.mark.asyncio
async def test_duplicate_membership_rejected(db_session):
    organization = Organization(name="Company A")
    user = User(
        full_name="User A",
        email="usera@example.com",
        password_hash="test_hash",
    )

    db_session.add_all([organization, user])
    await db_session.flush()

    db_session.add(
        Membership(
            organization_id=organization.id,
            user_id=user.id,
            role="analyst",
        )
    )
    await db_session.commit()

    db_session.add(
        Membership(
            organization_id=organization.id,
            user_id=user.id,
            role="viewer",
        )
    )

    with pytest.raises(IntegrityError):
        await db_session.commit()


@pytest.mark.asyncio
async def test_nonexistent_organization_rejected(db_session):
    user = User(
        full_name="User B",
        email="userb@example.com",
        password_hash="test_hash",
    )

    db_session.add(user)
    await db_session.commit()

    db_session.add(
        Membership(
            organization_id="nonexistent-org",
            user_id=user.id,
            role="analyst",
        )
    )

    with pytest.raises(IntegrityError):
        await db_session.commit()


@pytest.mark.asyncio
async def test_user_can_belong_to_multiple_organizations(db_session):
    organization_a = Organization(name="Company A")
    organization_b = Organization(name="Company B")

    user = User(
        full_name="Consultant",
        email="consultant@example.com",
        password_hash="test_hash",
    )

    db_session.add_all([
        organization_a,
        organization_b,
        user,
    ])

    await db_session.flush()

    db_session.add_all([
        Membership(
            organization_id=organization_a.id,
            user_id=user.id,
            role="finance_manager",
        ),
        Membership(
            organization_id=organization_b.id,
            user_id=user.id,
            role="analyst",
        ),
    ])

    await db_session.commit()

    result = await db_session.execute(
        select(Membership).where(Membership.user_id == user.id)
    )
    assert len(result.scalars().all()) == 2

@pytest.mark.asyncio
async def test_duplicate_department_rejected(db_session):
    organization = Organization(name="Company C")
    db_session.add(organization)
    await db_session.flush()

    db_session.add(
        Department(
            organization_id=organization.id,
            name="Engineering",
        )
    )
    await db_session.commit()

    db_session.add(
        Department(
            organization_id=organization.id,
            name="Engineering",
        )
    )

    with pytest.raises(IntegrityError):
        await db_session.commit()
