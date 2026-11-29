
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models import Membership, Organization, User
from app.schemas.organization import OrganizationCreate
from app.schemas.user import UserCreate


async def register_organization_owner(
    db: AsyncSession,
    user_data: UserCreate,
    organization_data: OrganizationCreate,
) -> tuple[User, Organization, Membership]:
    """
    Register a user, create their organization,
    and assign them the founder_admin role atomically.
    """

    normalized_email = str(user_data.email).lower()

    existing_user = await db.scalar(
        select(User).where(User.email == normalized_email)
    )

    if existing_user:
        raise ValueError("A user with this email already exists.")

    user = User(
        full_name=user_data.full_name,
        email=normalized_email,
        password_hash=hash_password(user_data.password),
        is_active=True,
    )

    organization = Organization(
        name=organization_data.name,
        legal_name=organization_data.legal_name,
        industry=organization_data.industry,
        employee_count=organization_data.employee_count,
        base_currency=organization_data.base_currency,
    )

    try:
        db.add_all([user, organization])

        # Generate database IDs before creating the membership.
        await db.flush()

        membership = Membership(
            user_id=user.id,
            organization_id=organization.id,
            role="founder_admin",
        )

        db.add(membership)

        await db.commit()

        await db.refresh(user)
        await db.refresh(organization)
        await db.refresh(membership)

        return user, organization, membership

    except IntegrityError as exc:
        await db.rollback()
        raise ValueError(
            "Registration failed because of a conflicting record."
        ) from exc

    except Exception:
        await db.rollback()
        raise
