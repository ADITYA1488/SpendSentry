
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.user import User
from app.schemas.user import UserCreate


async def create_user(
    db: AsyncSession,
    user_data: UserCreate,
) -> User:
    """Create a user with a securely hashed password."""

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

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user
