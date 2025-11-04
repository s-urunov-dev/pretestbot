"""Authentication endpoints"""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from pydantic import BaseModel
from passlib.context import CryptContext
from typing import Optional

from bot.database.models.user import User, UserType
from bot.database.db import get_async_session
from bot.utils.security import JWTHandler
from bot.api.schemas import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

class LoginRequest(BaseModel):
    telegram_id: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead

def hash_password(password: str) -> str:
    """Hash password using pbkdf2"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password"""
    return pwd_context.verify(plain_password, hashed_password)

@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    session: AsyncSession = Depends(get_async_session)
):
    """Login user with telegram_id or username/password and get JWT token"""
    user = None

    if login_data.telegram_id:
        result = await session.execute(
            select(User).where(User.telegram_id == login_data.telegram_id)
        )
        user = result.scalar_one_or_none()
    elif login_data.username and login_data.password:
        result = await session.execute(
            select(User).where(User.username == login_data.username)
        )
        user = result.scalar_one_or_none()
        if user and not verify_password(login_data.password, user.password_hash or ""):
            user = None

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials or user inactive"
        )

    # Create JWT token
    token = JWTHandler.create_access_token(
        data={"sub": user.id, "type": user.type}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user
    }

@router.post("/logout")
async def logout():
    """Logout user"""
    return {"detail": "Logged out successfully"}
