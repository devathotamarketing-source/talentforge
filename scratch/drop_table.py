import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def drop_table():
    engine = create_async_engine('postgresql+asyncpg://postgres:root@localhost:5432/TalentForge')
    async with engine.begin() as conn:
        await conn.execute(text("DROP TABLE IF EXISTS talentforge_org_templates CASCADE;"))
        print("Dropped talentforge_org_templates table successfully")
    await engine.dispose()

if __name__ == '__main__':
    asyncio.run(drop_table())
