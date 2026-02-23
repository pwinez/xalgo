import asyncio
import os
import sys
from dotenv import load_dotenv
import logging

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# We must load the .env variables first
load_dotenv()

# We manually import redis and sqlalchemy engines just for testing
try:
    import redis.asyncio as redis
except ImportError:
    print("Redis not installed. Run: pip install redis")
    exit(1)

try:
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy import text
except ImportError:
    print("SQLAlchemy not installed. Run: pip install sqlalchemy asyncpg")
    exit(1)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ConnectionTest")

async def test_redis():
    """Attempts to connect to Redis server and set a test key."""
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    logger.info(f"Testing Redis Connection at: {redis_url}")
    
    try:
        r = redis.from_url(redis_url)
        # Ping the server
        pong = await r.ping()
        if pong:
            logger.info("✅ Redis Ping Successful!")
            
            # Try setting and getting a key to double check
            await r.set("xalgo_test", "works")
            result = await r.get("xalgo_test")
            if result == b"works":
                logger.info("✅ Redis Read/Write Test Successful!")
        await r.aclose()
        return True
    except Exception as e:
         logger.error(f"❌ Redis Connection Failed: {e}")
         return False

async def test_postgres():
    """Attempts to connect to PostgreSQL database."""
    db_url = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:password@127.0.0.1:5433/xalgo")
    logger.info(f"Testing PostgreSQL Connection at: {db_url}")
    
    try:
        engine = create_async_engine(db_url)
        async with engine.connect() as conn:
            # Execute a simple SELECT 1 to verify the connection is active
            result = await conn.execute(text("SELECT 1"))
            val = result.scalar()
            if val == 1:
                 logger.info("✅ PostgreSQL Connection Successful!")
        await engine.dispose()
        return True
    except Exception as e:
         logger.error(f"❌ PostgreSQL Connection Failed: {e}")
         # Provide a helpful hint on common asyncpg missing driver error
         if "No module named 'asyncpg'" in str(e):
             logger.error("HINT: You need to install the asyncpg driver -> Run: pip install asyncpg")
         return False

async def run_all_tests():
    print("====================================")
    print("X-ALGORITHM CONNECTION TESTER")
    print("====================================\n")
    
    r_success = await test_redis()
    print("-" * 40)
    p_success = await test_postgres()
    
    print("\n====================================")
    if r_success and p_success:
         print("🎉 ALL SYSTEMS GO! Redis and PostgreSQL are fully connected. 🎉")
         print("Run Celery task: celery -A src.core.celery_app worker -l info -P solo")
    else:
         print("⚠️ SOME TESTS FAILED. Please review the errors above. ⚠️")

if __name__ == "__main__":
    asyncio.run(run_all_tests())
