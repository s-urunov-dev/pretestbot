import os
import logging
from dotenv import load_dotenv
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import SQLModel, select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from bot.config import DB_URL
from bot.database import models

logger = logging.getLogger(__name__)
load_dotenv()

engine = create_async_engine(
    DB_URL,
    echo=False,
    connect_args={"timeout": 10},
    pool_pre_ping=True
)

async_session = async_sessionmaker(
    engine,
    expire_on_commit=False,
    class_=AsyncSession
)


async def init_db():
    """Initialize database tables and create default admin"""
    try:
        logger.info("[v0] Starting database initialization...")
        async with engine.begin() as conn:
            logger.info("[v0] Creating tables if not exist...")
            await conn.run_sync(SQLModel.metadata.create_all)
        logger.info("[v0] Database initialization completed successfully")

        await create_default_admin()
    except Exception as e:
        logger.error(f"[v0] Error during database initialization: {e}", exc_info=True)
        raise


async def create_default_admin():
    """Create default admin user if not exists"""
    try:
        from bot.database.models.user import User, UserType
        from passlib.context import CryptContext

        pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

        existing_admin = await User.get(username="admin")

        if not existing_admin:
            admin = await User.create(
                telegram_id=999999999,
                username="admin",
                password_hash=pwd_context.hash("1"),
                full_name="System Admin",
                type=UserType.admin,
                is_registered=True,
                is_active=True,
                language="uz"
            )
            logger.info("[v0] Default admin user created successfully (username: admin, password: 1)")
        else:
            logger.info("[v0] Admin user already exists")
    except Exception as e:
        logger.error(f"[v0] Error creating default admin: {e}", exc_info=True)


async def get_session():
    """Get async session"""
    async with async_session() as session:
        yield session


async def get_async_session():
    """Get async session for FastAPI dependencies"""
    async with async_session() as session:
        yield session
