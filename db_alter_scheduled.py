import sys
import asyncio
from dotenv import load_dotenv
load_dotenv()
sys.path.append('.')

from src.db.database import AsyncSessionLocal
from sqlalchemy import text

async def add_column():
    async with AsyncSessionLocal() as session:
        try:
            await session.execute(text("ALTER TABLE scheduled_posts ADD COLUMN bot_id INTEGER REFERENCES bot_accounts(id) ON DELETE CASCADE;"))
            await session.commit()
            print("Successfully added bot_id to scheduled_posts.")
        except Exception as e:
            print("Already added or error:", e)

if __name__ == "__main__":
    asyncio.run(add_column())
