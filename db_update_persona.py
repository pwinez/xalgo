import sys
import asyncio
from dotenv import load_dotenv

load_dotenv()
sys.path.append('.')

from src.db.database import AsyncSessionLocal
from src.db.models import PersonaProfile
from sqlalchemy import select

async def update_persona():
    async with AsyncSessionLocal() as session:
        res = await session.execute(select(PersonaProfile).where(PersonaProfile.name.ilike('%flörtöz%')))
        p = res.scalars().first()
        if p:
            old_prompt = p.system_prompt
            # Replace the problematic rule
            import re
            
            # Find rule 5 and replace it entirely
            # It usually looks like "5. Etkileşim: ..."
            new_prompt = re.sub(
                r'5\. Etkileşim: .*', 
                r'5. Etkileşim: Takipçilerinle sürekli etkileşim halinde ol. Algoritmayı beslemek (Reply almak) için onlara sık sık sorular sor, merak uyandırıcı konular aç ve hatta tartışma yaratabilecek fikirler öne sür.', 
                old_prompt
            )
            
            p.system_prompt = new_prompt
            await session.commit()
            print("Persona başarıyla güncellendi!")
            print("Yeni Etkileşim Kuralı Eklendi.")
        else:
            print("Persona bulunamadı.")

if __name__ == "__main__":
    asyncio.run(update_persona())
