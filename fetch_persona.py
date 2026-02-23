import sys
import asyncio
from dotenv import load_dotenv

load_dotenv()
sys.path.append('.')

from src.db.database import AsyncSessionLocal
from src.db.models import PersonaProfile
from sqlalchemy import select

async def fetch():
    async with AsyncSessionLocal() as session:
        res = await session.execute(select(PersonaProfile).where(PersonaProfile.name.ilike('%flörtöz%')))
        p = res.scalars().first()
        if p:
            with open("persona_content.txt", "w", encoding="utf-8") as f:
                f.write(f"--- PERSONA ADI ---\n{p.name}\n\n--- SİSTEM PROMPTU ---\n{p.system_prompt}")
        else:
            with open("persona_content.txt", "w", encoding="utf-8") as f:
                f.write("Flörtöz personası bulunamadı.")

if __name__ == "__main__":
    asyncio.run(fetch())
