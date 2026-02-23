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
            
            # Append strict length and style rules to the system prompt
            if "Biçim:" in old_prompt:
                import re
                # Update Biçim rule to emphasize short form
                new_prompt = re.sub(
                    r'1\. Biçim: .*',
                    r'1. Biçim: Asla şiirsel, destansı veya uzun paragraflar yazma. Sadece 1 veya 2 çok kısa, vurucu cümle kur. Cümlelerine genellikle küçük harfle başla. Cümle sonlarında noktalama işareti kullanma veya üç nokta (...) kullanmayı tercih et.',
                    old_prompt
                )
                p.system_prompt = new_prompt
                await session.commit()
                print("Persona biçim kuralı başarıyla güncellendi (Kısa metin zorunluluğu).")
            else:
                p.system_prompt += "\n6. UZUNLUK VE STİL SIFIR TOLERANS: Twitter'dasın! Şiir yazmıyorsun. Maksimum 1-2 kısa, vurucu cümle kuracaksın. Metni gereksiz uzatma."
                await session.commit()
                print("Persona sonuna uzunluk kuralı eklendi.")
        else:
            print("Persona bulunamadı.")

if __name__ == "__main__":
    asyncio.run(update_persona())
