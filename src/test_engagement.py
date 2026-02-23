import asyncio
import sys
import os
from dotenv import load_dotenv

# Add project root to path so imports work
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(sys.path[-1], '.env'))

from src.db.database import AsyncSessionLocal
from src.db.models import BotAccount
from sqlalchemy import select
from src.browser.browser_manager import BrowserManager
from src.browser.x_navigator import XNavigator
import tempfile
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_reply_repost():
    logger.info("Starting verification script...")
    async with AsyncSessionLocal() as session:
        # Get an active bot
        bot_stmt = select(BotAccount).where(BotAccount.is_active == True)
        bot_res = await session.execute(bot_stmt)
        active_bot = bot_res.scalars().first()
        
        if not active_bot or not active_bot.session_cookies:
            logger.error("No active bot with cookies found in DB.")
            return
            
        logger.info(f"Using bot: {active_bot.username}")
        cookies = active_bot.session_cookies

    # Initialize Browser
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as temp_cookie_file:
        json.dump(cookies, temp_cookie_file)
        temp_cookie_path = temp_cookie_file.name
        
    manager = BrowserManager()
    try:
        page = await manager.init_browser()
        await manager.load_cookies(temp_cookie_path)
        nav = XNavigator(manager)
        
        # Go to a known safe page to test or just the timeline
        logger.info("Navigating to target tweet...")
        # Since I don't have a specific tweet, I'll go to the home timeline
        # and try to reply to the first tweet
        await page.goto("https://x.com/home")
        await asyncio.sleep(5) # Wait for timeline to load
        
        logger.info("Attempting to reply to the first tweet...")
        
        # Test Reply
        success = await nav.execute_algorithmic_engagement(
            tweet_selector="article[data-testid='tweet']", 
            action_type="reply", 
            content="Bu bir otomatik test mesajıdır. Merhaba dünya! 👋"
        )
        logger.info(f"Reply Action Result: {success}")
        
        await asyncio.sleep(3)
        
        # Test Repost
        logger.info("Attempting to repost the first tweet...")
        repost_success = await nav.execute_algorithmic_engagement(
            tweet_selector="article[data-testid='tweet']", 
            action_type="repost"
        )
        logger.info(f"Repost Action Result: {repost_success}")
        
        await asyncio.sleep(3)
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
    finally:
        await manager.close()
        try:
            os.remove(temp_cookie_path)
        except:
            pass
        logger.info("Test complete.")

if __name__ == "__main__":
    asyncio.run(test_reply_repost())
