import asyncio
from sqlalchemy import update, func
from app.core.database import AsyncSessionLocal
from app.models.models import User, CandidateUser

async def fix_status():
    async with AsyncSessionLocal() as session:
        await session.execute(update(User).values(status="active", last_login_at=func.now()))
        await session.execute(update(CandidateUser).values(status="active", last_login_at=func.now()))
        await session.commit()
        print("Updated all users to active and set last_login_at to now.")

if __name__ == "__main__":
    asyncio.run(fix_status())
