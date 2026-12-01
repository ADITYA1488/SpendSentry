
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token,
    verify_password,
)
from app.models.user import User
from app.schemas.user import LoginRequest


async def authenticate_user(
    db: AsyncSession,
    credentials: LoginRequest,
) -> str | None:
    """
    Authenticate a user and return a JWT access token.

    Return None when credentials are invalid.
    """

    normalized_email = str(credentials.email).lower()

    user = await db.scalar(
        select(User).where(
            User.email == normalized_email,
            User.is_active.is_(True),
        )
    )

    if user is None:
        return None

    if not verify_password(
        credentials.password,
        user.password_hash,
    ):
        return None

    return create_access_token(subject=user.id)
