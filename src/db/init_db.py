import asyncio
import os
import sys
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from src.db.database import engine
from src.db.models import Base

async def init_models():
    print("Veritabanı tabloları oluşturuluyor (Asenkron)...")
    async with engine.begin() as conn:
        # Create all tables declared that inherit from Base
        await conn.run_sync(Base.metadata.create_all)
    print("Tablolar başarıyla oluşturuldu!")

if __name__ == "__main__":
    asyncio.run(init_models())
