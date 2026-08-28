import asyncio
from app.db.session import async_session
from app.models.models import JobDescription
from sqlalchemy import select

async def main():
    async with async_session() as db:
        res = await db.execute(select(JobDescription).order_by(JobDescription.created_at.desc()).limit(1))
        jd = res.scalar_one_or_none()
        if jd: 
            print('custom_fields:', getattr(jd, 'custom_fields', 'Attribute missing'))
        else: 
            print('No JDs')

asyncio.run(main())
