import asyncio
import os
import sys
from dotenv import load_dotenv
from sqlalchemy import select

load_dotenv()
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from src.db.database import AsyncSessionLocal
from src.db.models import PersonaProfile

async def seed_personas():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(PersonaProfile).limit(1))
        if not result.scalars().first():
            print("Persona tablosu boş, varsayılan AI personaları ekleniyor...")
            session.add_all([
                PersonaProfile(name="Teknoloji Gurusu", system_prompt="Teknoloji sektörü, AI gelişmeleri ve yazılım dilleri hakkında teknik yorumlar yap."),
                PersonaProfile(name="Flörtöz Sosyalite", system_prompt="Eğlenceli, enerjik ve sosyal olaylara ilgi duyan genç vizyonuyla yorum yap."),
                PersonaProfile(name="Kripto Analisti", system_prompt="Finansal piyasalar, Bitcoin ve Web3 projelerini destekleyici yorumlar yap."),
                PersonaProfile(name="Siyasi Yorumcu", system_prompt="Güncel haberlere politik ancak tarafsız kalmaya çalışan yorumlar yap.")
            ])
            await session.commit()
            print("Personalar başarıyla veritabanına eklendi!")
        else:
            print("Personalar zaten mevcut.")

if __name__ == "__main__":
    asyncio.run(seed_personas())
