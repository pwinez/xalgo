import sys
import asyncio
from dotenv import load_dotenv
load_dotenv()
sys.path.append('.')

from src.db.database import AsyncSessionLocal
from src.db.models import PersonaProfile, BotAccount
from sqlalchemy import select, delete

async def main():
    async with AsyncSessionLocal() as session:
        res = await session.execute(select(PersonaProfile))
        personas = res.scalars().all()
        print('Current Personas:', [(p.id, p.name) for p in personas])
        
if __name__ == "__main__":
    asyncio.run(main())
