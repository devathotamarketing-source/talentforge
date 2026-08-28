import asyncio
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.models.models import ChatMessage

async def check_unread_status():
    async with AsyncSessionLocal() as session:
        # Check all messages and their read status
        query = select(ChatMessage).order_by(ChatMessage.created_at.desc()).limit(10)
        result = await session.execute(query)
        messages = result.scalars().all()
        
        print("\n--- Recent Messages ---")
        for msg in messages:
            print(f"ID: {msg.id} | From: {msg.sender_id} | To: {msg.recipient_id} | Content: {msg.content[:20]} | Is Read: {msg.is_read}")

if __name__ == "__main__":
    asyncio.run(check_unread_status())
