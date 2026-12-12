import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.farmer import Farmer

async def run():
    async with AsyncSessionLocal() as session:
        res = await session.execute(select(Farmer))
        farmers = res.scalars().all()
        for f in farmers:
            print(f'Farmer: {f.name}, is_active: {f.is_active}, is_approved: {f.is_approved}, email: {f.email}')

asyncio.run(run())
