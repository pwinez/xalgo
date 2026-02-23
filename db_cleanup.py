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
        # Check current personas
        res = await session.execute(select(PersonaProfile))
        personas = res.scalars().all()
        print('Current Personas:', [p.name for p in personas])
        
        flortoz_id = None
        for p in personas:
            if 'flörtöz' in p.name.lower():
                flortoz_id = p.id
                print(f"Found flörtöz persona: {p.name} with ID {p.id}")
                break
        
        if flortoz_id is None:
            print("Could not find 'flörtöz' persona! Not deleting anything.")
        else:
            print(f"Deleting all personas except ID {flortoz_id}...")
            res_bots = await session.execute(select(BotAccount))
            bots = res_bots.scalars().all()
            for b in bots:
                if b.persona_id != flortoz_id:
                    print(f"Resetting persona for bot {b.username}...")
                    b.persona_id = flortoz_id # Actually let's just assign them to flortoz
            
            stmt = delete(PersonaProfile).where(PersonaProfile.id != flortoz_id)
            await session.execute(stmt)
            await session.commit()
            print('Delete successful.')

if __name__ == "__main__":
    asyncio.run(main())
