
import asyncio
from sqlalchemy import text
from app.core.database import engine

async def update_constraints():
    async with engine.begin() as conn:
        print("Dropping old constraint...")
        await conn.execute(text("ALTER TABLE talentforge_job_descriptions DROP CONSTRAINT IF EXISTS check_jd_status;"))
        print("Adding new constraint...")
        await conn.execute(text("ALTER TABLE talentforge_job_descriptions ADD CONSTRAINT check_jd_status CHECK (status IN ('draft','final','in_review','approved','declined','pushed_to_csod','push_to_csod'));"))
        print("Done!")

if __name__ == "__main__":
    asyncio.run(update_constraints())
