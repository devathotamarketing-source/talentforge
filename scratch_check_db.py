import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def check_db():
    engine = create_async_engine('postgresql+asyncpg://postgres:root@localhost:5432/TalentForge')
    async with engine.begin() as conn:
        res = await conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname = 'public';"))
        tables = [r[0] for r in res.fetchall()]
        print('Tables in DB:')
        for t in tables:
            print('  -', t)
    await engine.dispose()

if __name__ == '__main__':
    asyncio.run(check_db())
