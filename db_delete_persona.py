import sys
import asyncio
from dotenv import load_dotenv
load_dotenv()
sys.path.append('.')

from src.db.database import AsyncSessionLocal
from src.db.models import PersonaProfile, BotAccount
from sqlalchemy import delete, select

async def main():
    async with AsyncSessionLocal() as session:
        # Reset bot personas to None
        res_bots = await session.execute(select(BotAccount))
        bots = res_bots.scalars().all()
        for b in bots:
            b.persona_id = None
            
        await session.execute(delete(PersonaProfile))
        await session.commit()
        print('All personas deleted.')
        
if __name__ == "__main__":
    asyncio.run(main())
