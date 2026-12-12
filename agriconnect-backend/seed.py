import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal, engine, Base
from app.models.product import Category
from app.models.notification import Admin
from app.utils.security import get_password_hash

async def seed_data():
    print("Seeding database...")
    async with AsyncSessionLocal() as session:
        # Check if categories already exist
        from sqlalchemy import select
        result = await session.execute(select(Category))
        categories = result.scalars().all()
        
        if not categories:
            print("Creating default categories...")
            default_categories = [
                Category(name="Vegetables", icon="V", slug="vegetables"),
                Category(name="Fruits", icon="F", slug="fruits"),
                Category(name="Grains", icon="G", slug="grains"),
                Category(name="Dairy", icon="D", slug="dairy"),
                Category(name="Flowers", icon="FL", slug="flowers"),
                Category(name="Herbs", icon="H", slug="herbs"),
            ]
            session.add_all(default_categories)
        
        # Check if admin exists
        result = await session.execute(select(Admin).where(Admin.email == "admin@agriconnect.com"))
        admin = result.scalars().first()
        if not admin:
            print("Creating default admin account (admin@agriconnect.com / password123)...")
            new_admin = Admin(
                name="System Admin",
                email="admin@agriconnect.com",
                password_hash=get_password_hash("password123")
            )
            session.add(new_admin)

        try:
            await session.commit()
            print("Seeding complete!")
        except Exception as e:
            await session.rollback()
            print(f"Seeding failed: {e}")

if __name__ == "__main__":
    asyncio.run(seed_data())
