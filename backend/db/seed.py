"""
Database seed: creates admin user on first startup if not present.
"""
from sqlalchemy import select

from db.session import AsyncSessionLocal
from models.user import User
from core.security import get_password_hash
from core.config import settings


async def seed_admin():
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.email == settings.ADMIN_EMAIL)
        )
        existing = result.scalar_one_or_none()
        if not existing:
            admin = User(
                email=settings.ADMIN_EMAIL,
                hashed_password=get_password_hash(settings.ADMIN_PASSWORD),
                full_name=settings.ADMIN_FULL_NAME,
                role="admin",
                is_active=True,
            )
            session.add(admin)
            await session.commit()
            print(f"[SEED] Admin user created: {settings.ADMIN_EMAIL}")
        else:
            print("[SEED] Admin user already exists, skipping.")
