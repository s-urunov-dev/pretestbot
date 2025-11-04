"""FastAPI dependency injection helpers"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from bot.database.models.user import User, UserType
from bot.database.db import get_async_session
from bot.utils.security import JWTHandler

# 🔐 Faqat Bearer token orqali himoya qilish
security = HTTPBearer()

async def get_current_user(
    credentials = Depends(security),
    session: AsyncSession = Depends(get_async_session)
) -> User:
    """Get current authenticated user from JWT token"""
    token = credentials.credentials  # headerdagi tokenni olamiz
    payload = JWTHandler.verify_token(token)  # tokenni tekshiramiz

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    return user


async def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """Verify current user is admin or grand"""
    if current_user.type not in [UserType.admin, UserType.grand]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


async def get_operator_user(current_user: User = Depends(get_current_user)) -> User:
    """Verify current user is operator"""
    if current_user.type not in [UserType.operator, UserType.admin, UserType.grand]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operator access required"
        )
    return current_user


async def get_grand_user(current_user: User = Depends(get_current_user)) -> User:
    """Verify current user is grand"""
    if current_user.type != UserType.grand:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Grand user access required"
        )
    return current_user
