import asyncio
import random
import logging
from typing import Optional

from src.browser.browser_manager import BrowserManager
from src.core.x_algorithm import (
    DWELL_TIME_MIN_SEC, 
    DWELL_TIME_MAX_SEC, 
    THREAD_DWELL_MIN_SEC, 
    THREAD_DWELL_MAX_SEC
)

logger = logging.getLogger("XNavigator")

class XNavigator:
    """
    Handles Algorithmic scrolling, dwell time simulation, and interaction logic
    strictly built to evade 'Fast Scroll' and 'Bot' penalties while maximizing Predictive Score.
    """
    def __init__(self, browser_manager: BrowserManager):
        self.manager = browser_manager

    @property
    def page(self):
        return self.manager.page

    async def randomized_human_scroll(self, scroll_amount: int = 500, direction: str = "down"):
        """
        Simulates human-like timeline scrolling to bypass 'Fast Scroll' penalty.
        Scrolls by variable pixel chunks with randomized micro-delays mimicking a human finger/mouse wheel.
        """
        if not self.page:
            logger.error("Page is not initialized.")
            return

        current_scroll = 0
        scroll_sign = 1 if direction == "down" else -1

        logger.debug(f"Starting human-like scroll: {scroll_amount}px {direction}")
        while current_scroll < scroll_amount:
            # Human-like variable scrolling step
            chunk = random.randint(30, 150)
            if current_scroll + chunk > scroll_amount:
                chunk = scroll_amount - current_scroll

            # Use JS window scrollBy, simulating wheel tick
            await self.page.evaluate(f"window.scrollBy(0, {chunk * scroll_sign});")
            current_scroll += chunk
            
            # Micro-delays between scroll ticks to evade velocity tracking
            await asyncio.sleep(random.uniform(0.03, 0.2))

        # A larger pause at the end of a long swipe
        await asyncio.sleep(random.uniform(0.5, 1.5))
        logger.debug("Human scroll sequence completed.")

    async def dwell_on_tweet(self, element_selector: str, is_thread: bool = False):
        """
        Simulates the required Dwell Time to inflate the Dwell multiplier.
        Requires 15-45s for standalone tweets, 5-10s per thread node.
        """
        if is_thread:
            dwell_time = random.uniform(THREAD_DWELL_MIN_SEC, THREAD_DWELL_MAX_SEC)
        else:
            dwell_time = random.uniform(DWELL_TIME_MIN_SEC, DWELL_TIME_MAX_SEC)
        
        logger.info(f"Dwelling on target tweet for {dwell_time:.2f} seconds...")
        
        # We don't just sleep; we simulate reading behavior to maintain active tracking metrics
        await self.simulate_reading_behavior(element_selector, dwell_time)

    async def simulate_reading_behavior(self, selector: str, duration: float):
        """
        Performs subtle mouse movements and micro-scrolls during dwell time
        to register as an 'active read' rather than arbitrary background inactivity.
        """
        elapsed = 0.0
        while elapsed < duration:
            try:
                # Find the element to hover around it
                element = await self.page.query_selector(selector)
                if element:
                    box = await element.bounding_box()
                    if box:
                        target_x = box['x'] + random.uniform(10, box['width'] - 10)
                        target_y = box['y'] + random.uniform(10, box['height'] - 10)
                        
                        # Move mouse smoothly over the tweet body
                        await self.page.mouse.move(target_x, target_y, steps=random.randint(5, 15))
            except Exception as e:
                logger.debug(f"Reading behavior micro-movement failed (element off-screen?): {e}")
            
            # Periodic random tiny scroll while reading
            if random.random() > 0.7:
                await self.page.evaluate(f"window.scrollBy(0, {random.choice([-20, 20, 30])});")

            # Sleep in chunks to allow for continuous behavior loops
            chunk = min(random.uniform(1.0, 3.5), duration - elapsed)
            await asyncio.sleep(chunk)
            elapsed += chunk

    async def get_tweet_text(self, tweet_selector: str) -> str:
        """
        Extracts the text content from the target tweet to feed to the AI model.
        """
        try:
            element = await self.page.query_selector(tweet_selector)
            if element:
                # Primary text content block in X
                text_el = await element.query_selector("div[data-testid='tweetText']")
                if text_el:
                    return await text_el.inner_text()
                # Fallback to the whole article's text if the specific text block is missing
                return await element.inner_text()
        except Exception as e:
            logger.error(f"Failed to extract tweet text: {e}")
        return "Generic tweet about tech or algorithm."

    async def publish_tweet(self, content: str, media_paths: list = None, typing_speed_wpm: int = 25) -> bool:
        """
        Navigates to the composer and publishes a new tweet (optionally with images).
        """
        logger.info("Executing High-Priority Action: Publish New Tweet")
        
        try:
            compose_url = "https://x.com/compose/tweet"
            if self.page.url != compose_url:
                 await self.page.goto(compose_url)
                 await self.manager.humanized_delay(2.0, 4.0)
                 
            # Wait for the text area to appear
            text_area = await self.page.wait_for_selector("div[data-testid='tweetTextarea_0']", timeout=10000)
            if not text_area:
                 logger.error("Could not find the tweet composer textarea.")
                 return False
                 
            # Type the content dynamically via keyboard simulation
            cpm = max(1, typing_speed_wpm * 5)
            delay_ms = min(250, int(60000 / cpm))
            
            await text_area.click(force=True)
            estimated_sec = (len(content) * delay_ms) / 1000.0
            logger.info(f"Tweet klavyeden tuşlanıyor... (Tahmini süre: {estimated_sec:.1f} saniye)")
            
            await self.page.keyboard.type(content, delay=delay_ms)
            await self.manager.humanized_delay(1.0, 2.0)
            
            # Media upload
            if media_paths and len(media_paths) > 0:
                logger.info(f"Medya yükleniyor: {media_paths}")
                file_input = await self.page.query_selector("input[data-testid='fileInput']")
                if file_input:
                    try:
                        await file_input.set_input_files(media_paths)
                        await self.manager.humanized_delay(3.0, 5.0) # Wait for upload preview
                    except Exception as e:
                        logger.error(f"Medya yükleme hatası: {e}")
                    
            # Click the Post button
            post_button = await self.page.query_selector("div[data-testid='tweetButton']")
            if post_button:
                 await post_button.click(force=True)
                 logger.info("Tweet başarıyla gönderildi.")
                 await self.manager.humanized_delay(2.0, 4.0)
                 return True
            else:
                 logger.error("Tweet gönder butonu bulunamadı.")
                 return False
        except Exception as e:
            logger.error(f"Tweet paylaşımı sırasında hata oluştu: {e}")
            return False

    async def execute_algorithmic_engagement(self, tweet_selector: str, action_type: str, content: Optional[str] = None, typing_speed_wpm: int = 25):
        """
        Executes engagement prioritizing Hierarchy. Strictly ensures Dwell Time precedes interaction.
        Supported action_type: 'reply', 'repost', 'like'
        """
        # 1. Enforce Mandatory Dwell Time Prediction Score boost
        await self.dwell_on_tweet(tweet_selector)

        # 2. Add randomized human interaction delay before the actual click
        await self.manager.humanized_delay(2.0, 5.0)

        element = await self.page.query_selector(tweet_selector)
        if not element:
            logger.warning(f"Tweet selector '{tweet_selector}' not found. Aborting engagement.")
            return False

        # Robust Fallback Selectors
        REPLY_SELECTORS = ["[data-testid='reply']", "div[aria-label*='Reply']", "div[data-testid='caret']~div [data-testid='reply']"]
        REPOST_SELECTORS = ["[data-testid='retweet']", "div[aria-label*='Repost']", "div[aria-label*='Retweet']"]
        LIKE_SELECTORS = ["[data-testid='like']", "div[aria-label*='Like']"]
        
        async def wait_for_any_selector(base_element, selectors, max_timeout=3000):
            for selector in selectors:
                try:
                    btn = await base_element.wait_for_selector(selector, timeout=int(max_timeout/len(selectors)))
                    if btn: return btn
                except Exception:
                    continue
            return None
        
        if action_type == "reply" and content:
            logger.info("Executing High-Priority Action: Reply (Weight: 27x)")
            # Simulate clicking the reply icon
            reply_button = await wait_for_any_selector(element, REPLY_SELECTORS)
            if reply_button:
                await reply_button.click(force=True)
                await self.manager.humanized_delay(1.0, 3.0)
                
                # Twitter opens a modal for reply, we need to focus the text area
                # A more robust broader search across the page body
                text_area = await self.page.query_selector("div[data-testid='tweetTextarea_0']")
                if text_area:
                    # Type the content dynamically via keyboard simulation (not paste)
                    # Convert WPM to ms per character (Assuming 5 chars per word)
                    # We cap the delay so that extremely slow WPM settings don't literally freeze the workflow for 5 minutes
                    cpm = max(1, typing_speed_wpm * 5)
                    delay_ms = min(250, int(60000 / cpm))
                    
                    await text_area.click(force=True)
                    
                    # Log to terminal so user doesn't think the app is frozen
                    estimated_sec = (len(content) * delay_ms) / 1000.0
                    logger.info(f"Yorum klavyeden tuşlanıyor... (Tahmini süre: {estimated_sec:.1f} saniye)")
                    
                    await self.page.keyboard.type(content, delay=delay_ms) # Type like a human
                    await self.manager.humanized_delay(1.0, 2.0)
                    
                    # X allows submitting a focused tweet via Ctrl+Enter (or Cmd+Enter on Mac).
                    await self.page.keyboard.press("Control+Enter")
                    logger.info("Reply submitted via Control+Enter shortcut.")
                    
                    # Safety fallback click if Ctrl+Enter didn't register
                    await self.manager.humanized_delay(1.0, 1.5)
                    POST_SELECTORS = ["div[data-testid='tweetButton']", "div[data-testid='tweetButtonInline']", "div[data-testid='replyButton']"]
                    post_button = await wait_for_any_selector(self.page, POST_SELECTORS, max_timeout=1000)
                    if post_button:
                        await post_button.click(force=True)
                        logger.info("Reply submitted via fallback UI Button click.")
                else:
                    logger.warning("Could not find the reply text area modal.")
                    
        elif action_type == "repost":
            logger.info("Executing High-Priority Action: Repost (Weight: 20x)")
            # Simulate clicking the repost icon
            repost_button = await wait_for_any_selector(element, REPOST_SELECTORS)
            if repost_button:
                await repost_button.click(force=True)
                await self.manager.humanized_delay(1.0, 2.0)
                # Click the confirm repost in dialog
                confirm = await self.page.query_selector("[data-testid='retweetConfirm']")
                if confirm:
                     await confirm.click(force=True)
                     logger.info("Repost successfully submitted.")
                else:
                     logger.warning("Could not find the confirm repost button.")

        elif action_type == "like":
            logger.info("Executing Low-Priority Action: Like (Weight: 0.5x)")
            # Simulate clicking the like icon
            like_button = await wait_for_any_selector(element, LIKE_SELECTORS)
            if like_button:
                 await like_button.click(force=True)
                 
        # Rest period after an action
        await self.manager.humanized_delay(1.5, 4.0)
        return True

