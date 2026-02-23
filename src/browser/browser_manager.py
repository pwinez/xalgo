import asyncio
import os
import json
import logging
from typing import Optional, Dict

from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from fake_useragent import UserAgent

# Configure loguru or standard logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("BrowserManager")

class BrowserManager:
    """
    Manages Playwright browser instances specifically tuned for strict anti-ban and stealth operations.
    Focuses on Cookie-based logins, deep fingerprint isolation, and proxy management.
    """
    
    def __init__(self, proxy_ip: Optional[str] = None, proxy_port: Optional[str] = None, proxy_username: Optional[str] = None, proxy_password: Optional[str] = None):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.ua = UserAgent(os="windows", browsers=["chrome"])  # Targeting Windows Chrome for highest global footprint match
        
        # Proxy Setup
        self.proxy_config = None
        if proxy_ip and proxy_port:
             self.proxy_config = {
                "server": f"http://{proxy_ip}:{proxy_port}",
                "username": proxy_username,
                "password": proxy_password
             } if proxy_username else {"server": f"http://{proxy_ip}:{proxy_port}"}

    async def init_browser(self, headless: bool = True) -> Page:
        """
        Initializes the browser and a strictly isolated context.
        Injects stealth scripts and configures the environment to bypass basic WebDriver checks.
        """
        logger.info("Initializing Playwright BrowserManager...")
        self.playwright = await async_playwright().start()
        
        # Launch Chromium with specific flags to reduce automation fingerprints
        launch_args = [
            "--disable-blink-features=AutomationControlled",
            "--disable-web-security",
            "--disable-features=IsolateOrigins,site-per-process",
            "--disable-infobars"
        ]
        
        self.browser = await self.playwright.chromium.launch(
            headless=headless,
            args=launch_args,
            proxy=self.proxy_config
        )

        # Generate a consistent, isolated identity per session
        user_agent = self.ua.random
        logger.debug(f"Using Generated User-Agent: {user_agent}")

        self.context = await self.browser.new_context(
            user_agent=user_agent,
            viewport={"width": 1920, "height": 1080}, # Standard resolution
            device_scale_factor=1,
            is_mobile=False,
            has_touch=False,
            locale="en-US",
            timezone_id="America/New_York",
            permissions=["geolocation"], # We can spoof later if needed
            proxy=self.proxy_config
        )

        # Deep Stealth Injection: Overriding standard navigator objects
        stealth_js = """
            // Pass the Webdriver Test
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });

            // Mock languages and plugins to look more natural
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });

            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3] // Spoofing plugin array length
            });
            
            // Overwrite the `window.chrome` object
            window.chrome = {
                runtime: {}
            };
        """
        await self.context.add_init_script(stealth_js)
        
        self.page = await self.context.new_page()
        logger.info("Browser initialized successfully in stealth mode.")
        return self.page

    async def load_cookies(self, cookie_file_path: str):
         """
         Strictly applies cookie-based authentication to bypass login anomaly triggers.
         Expects a standard Playwright JSON cookie file.
         """
         if not self.context:
             logger.error("Cannot load cookies. BrowserContext is not initialized.")
             raise Exception("Context not initialized. Call init_browser() first.")
             
         if not os.path.exists(cookie_file_path):
             logger.error(f"Cookie file not found at path: {cookie_file_path}")
             raise FileNotFoundError(f"Missing cookie file: {cookie_file_path}")

         try:
             with open(cookie_file_path, "r", encoding="utf-8") as f:
                 cookies = json.load(f)
                 
             # Normalize common cookie export formats for Playwright
             for cookie in cookies:
                 if 'sameSite' in cookie:
                     val = str(cookie['sameSite']).lower()
                     if val in ['no_restriction', 'none']:
                         cookie['sameSite'] = 'None'
                     elif val == 'lax':
                         cookie['sameSite'] = 'Lax'
                     elif val == 'strict':
                         cookie['sameSite'] = 'Strict'
                     else:
                         del cookie['sameSite']
                         
             await self.context.add_cookies(cookies)
             logger.info(f"Successfully injected {len(cookies)} cookies from {cookie_file_path}.")
         except Exception as e:
             logger.error(f"Failed to parse or inject cookies: {e}")
             raise

    async def humanized_delay(self, min_seconds: float = 3.0, max_seconds: float = 8.0):
        """
        Injects a randomized delay to simulate human pauses between actions.
        Default recommended limits: 3 to 8 seconds.
        """
        import random
        delay = random.uniform(min_seconds, max_seconds)
        logger.debug(f"Humanized pause: sleeping for {delay:.2f} seconds.")
        await asyncio.sleep(delay)

    async def close(self):
        """Clean shutdown of the browser and playwright instance."""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("BrowserManager shutdown complete.")

# Usage Example:
# async def run():
#     manager = BrowserManager()
#     page = await manager.init_browser(headless=False)
#     await manager.load_cookies("account_1_cookies.json")
#     await page.goto("https://x.com")
#     await manager.humanized_delay(4, 7)
#     await manager.close()
#
# if __name__ == "__main__":
#     asyncio.run(run())
