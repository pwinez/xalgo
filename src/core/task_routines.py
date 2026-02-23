import asyncio
import logging

from src.core.celery_app import celery_app
from src.browser.browser_manager import BrowserManager
from src.browser.x_navigator import XNavigator
from src.ai.gemini_client import GeminiEngine
from src.ai.persona import get_persona
from src.core.x_algorithm import EngagementDecision

logger = logging.getLogger("TaskRoutines")

@celery_app.task(name="execute_smart_timeline_engagement")
def execute_smart_timeline_engagement(account_id: int, target_tweet_url: str):
    """
    Background worker task dispatched to run perfectly synced with the 30-60 min Distribution Window.
    Instantiates the stealth Browser context, queries Gemini, and executes the algorithmically optimal action.
    """
    # In a full production system, we'd query the PostgreSQL DB via SQLAlchemy here
    # to retrieve Account Proxy, strict persona configuration, and valid cookie payload.
    cookie_path = f"data/cookies/account_{account_id}.json"
    persona_config = get_persona("tech") 
    
    # Run asynchronous Playwright sequence via synchronous celery worker wrapper
    asyncio.run(_async_smart_engagement(cookie_path, target_tweet_url, persona_config))

async def _async_smart_engagement(cookie_path: str, target_tweet_url: str, persona_config):
    logger.info(f"Starting smart engagement sequence for {target_tweet_url}")
    
    # Proxy configurations should be fetched from DB and injected here
    manager = BrowserManager() 
    
    try:
        # 1. Stealth Initialization
        page = await manager.init_browser()
        await manager.load_cookies(cookie_path) # Will throw FileNotFoundError if no cookies exist yet
        
        nav = XNavigator(manager)
        gemini = GeminiEngine()
        decision_engine = EngagementDecision()

        logger.info(f"Navigating to {target_tweet_url}")
        await page.goto(target_tweet_url)
        
        # 2. Algorithmic Penalty Evasion (Humanized Scroll)
        await nav.randomized_human_scroll(400, "down")
        
        # 3. Dynamic content extraction
        # (Mocking the extraction from the DOM for this codebase template)
        target_tweet_content = "Social media algorithms value deep interaction..."
        
        # 4. Consult Engagement Hierarchy for Max ROI
        optimal_action = decision_engine.get_priority_action() 
        
        if optimal_action == 'reply':
            logger.info("Decision Engine selected HIGH PRIORITY: Reply.")
            # 5. Generate AI Contextual Reply
            reply_text = gemini.generate_smart_reply(target_tweet_content, persona_config, sentiment_goal="agree")
            
            # 6. Algorithmic Action execution (Dwell time prediction score boost enforced inside)
            await nav.execute_algorithmic_engagement("article[data-testid='tweet']", action_type="reply", content=reply_text)
            
        elif optimal_action == 'repost':
            await nav.execute_algorithmic_engagement("article[data-testid='tweet']", action_type="repost")
            
        logger.info(f"Successfully completed '{optimal_action}' sequence.")
        
    except FileNotFoundError as e:
         logger.error(f"Cannot run end-to-end task without valid session cookies: {e}")
    except Exception as e:
         logger.error(f"Task sequence failed with unexpected error: {e}")
    finally:
         await manager.close()

@celery_app.task(name="execute_engagement_workflow")
def execute_engagement_workflow(payload: dict):
    """
    Executes a custom engagement sequence sent from the Auto Engagement UI.
    Receives JSON payload defining exact sequence, duration, and probability.
    """
    logger.info(f"Received custom engagement workflow: {payload}")
    
    target_url = payload.get("target_url", "Bilinmeyen hedef")
    bot_count = payload.get("bot_count", 0)
    sequence = payload.get("action_sequence", [])
    
    logger.info(f"[{target_url}] {bot_count} bot ile gerçek operasyon başlatılıyor...")
    
    selected_bots = payload.get("selected_bots", [])
    
    # In a full production loop, this would iterate or distribute tasks across the 'bot_count'
    asyncio.run(_async_custom_engagement(target_url, sequence, selected_bots))
    return {"status": "success", "processed_steps": len(sequence)}

async def _async_custom_engagement(target_url: str, sequence: list, selected_bots: list):
    try:
        from src.db.database import AsyncSessionLocal
        from src.db.models import BotAccount, PersonaProfile, ActionLog
        from sqlalchemy import select
        
        for bot_config in selected_bots:
            bot_id = bot_config.get("bot_id")
            if not bot_id: continue
            
            logger.info(f">>> Sıradaki Hesap Başlatılıyor: @{bot_config.get('username', 'Gizli')} <<<")
            logger.info(f"    Kotalar: {bot_config.get('max_likes')} Beğeni, {bot_config.get('max_replies')} Yorum, {bot_config.get('max_reposts')} RT")
            
            async with AsyncSessionLocal() as session:
                bot_stmt = select(BotAccount).where(BotAccount.id == bot_id)
                bot_res = await session.execute(bot_stmt)
                active_bot = bot_res.scalars().first()
                
                if not active_bot or not active_bot.session_cookies:
                    logger.warning(f"Bağlantı Cookieleri eksik, hesap atlanıyor: {bot_id}")
                    continue
                    
                cookies = active_bot.session_cookies
                
                # 2. Extract Persona
                persona_config = get_persona("tech") # Fallback
                if active_bot.persona_id:
                    per_stmt = select(PersonaProfile).where(PersonaProfile.id == active_bot.persona_id)
                    per_res = await session.execute(per_stmt)
                    db_persona = per_res.scalars().first()
                    if db_persona:
                        from src.ai.persona import BotPersona
                        persona_config = BotPersona(
                            name=active_bot.username,
                            niche="custom", 
                            tone="Debater", 
                            system_prompt_header=db_persona.system_prompt
                        )
            
            # 3. Initialize Browser
            import tempfile, json
            with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as temp_cookie_file:
                json.dump(cookies, temp_cookie_file)
                temp_cookie_path = temp_cookie_file.name
                
            manager = BrowserManager()
            try:
                page = await manager.init_browser()
                await manager.load_cookies(temp_cookie_path)
                
                nav = XNavigator(manager)
                gemini = GeminiEngine()
                
                if target_url and target_url.startswith("http"):
                    logger.info(f"Navigating to exact target: {target_url}")
                    await page.goto(target_url)
                    await asyncio.sleep(2)
                else:
                    logger.info("No specific URL provided, navigating to 'For You' timeline")
                    await page.goto("https://x.com/home")
                    await asyncio.sleep(3)

                # Counters for this bot's session
                likes_done = 0
                reposts_done = 0
                replies_done = 0
                
                # Calculate target quotas filtering by what's actually in our sequence
                target_likes = bot_config.get("max_likes", 0) if any(s.get("action") == "like" for s in sequence) else 0
                target_reposts = bot_config.get("max_reposts", 0) if any(s.get("action") == "repost" for s in sequence) else 0
                target_replies = bot_config.get("max_replies", 0) if any(s.get("action") == "reply" for s in sequence) else 0

                # 4. Execute the Payload Sequence
                # Fallback max loops to prevent infinite scrolling if probabilities keep missing
                # Multiply required interactions by 5 as a safety buffer for scattered probabilities
                max_loops = 1 if target_url else max(10, (target_likes + target_reposts + target_replies) * 5)
                loop_count = 0
                
                while loop_count < max_loops:
                    # Break early if all valid quotas are perfectly fulfilled
                    if (likes_done >= target_likes and 
                        reposts_done >= target_reposts and 
                        replies_done >= target_replies and not target_url):
                        
                        logger.info("🔥 Tüm kotalar başarıyla dolduruldu. Görev sekansından çıkılıyor...")
                        break

                    loop_count += 1
                    if not target_url:
                        logger.info(f"--- Timeline organik ilerleme (Tur {loop_count}/{max_loops}) | Mevcut Skor: L:{likes_done}/{target_likes} RT:{reposts_done}/{target_reposts} Y:{replies_done}/{target_replies} ---")
                        await nav.randomized_human_scroll(600, "down")
                        await asyncio.sleep(2)
                        
                    for step in sequence:
                        action = step.get("action")
                        
                        # Quota Checks
                        if action == "like" and likes_done >= bot_config.get("max_likes", 0):
                            logger.info("Maksimum Beğeni kotasına ulaşıldı, eylem atlanıyor.")
                            continue
                        if action == "repost" and reposts_done >= bot_config.get("max_reposts", 0):
                            logger.info("Maksimum RT kotasına ulaşıldı, eylem atlanıyor.")
                            continue
                        if action == "reply" and replies_done >= bot_config.get("max_replies", 0):
                            logger.info("Maksimum Yorum kotasına ulaşıldı, eylem atlanıyor.")
                            continue
                            
                        # Check Probability Constraint first
                        prob = step.get("probability", 1.0)
                        import random
                        if random.random() > prob:
                            logger.info(f"Olasılık es geçildi ({prob}). Adım atlanıyor: {action}")
                            continue
                        
                        # We need to find a unique tweet to interact with
                        # Wait for tweets to be present
                        tweets = await nav.page.query_selector_all("article[data-testid='tweet']")
                        import random
                        
                        if not tweets:
                            logger.warning("Timeline'da tweet bulunamadı, bekleniyor...")
                            await asyncio.sleep(2)
                            continue
                            
                        # Try to pick a new tweet we haven't interacted with yet in this loop
                        # If a target URL was provided, we stay on it, otherwise we pick randomly
                        target_element = None
                        if target_url:
                            target_element = tweets[0] # The main tweet on the page
                            current_url = target_url
                        else:
                            # Pick a random tweet from the visible ones
                            import random
                            target_element = random.choice(tweets[:5]) # Pick from top 5 visible
                            
                            # Try to extract its link for logging to prevent duplicates in our DB
                            try:
                                link_element = await target_element.query_selector("a[dir='ltr']")
                                current_url = await link_element.get_attribute("href") if link_element else f"timeline_{random.randint(1000, 9999)}"
                                if current_url and not current_url.startswith("http"):
                                    current_url = f"https://x.com{current_url}"
                            except:
                                current_url = f"timeline_{random.randint(1000, 9999)}"
                                
                            # Scroll the element into view safely
                            try:
                                await target_element.scroll_into_view_if_needed()
                                await asyncio.sleep(1)
                            except:
                                pass
                        
                        # We use JS to assign a temporary unique ID to the element so x_navigator can target it exactly
                        # without just grabbing the very first 'article' on the whole page
                        unique_id = f"target_tweet_{random.randint(10000, 99999)}"
                        await nav.page.evaluate(f"(el) => el.id = '{unique_id}'", target_element)
                        exact_selector = f"#{unique_id}"
                        
                        logger.info(f"Eylem Tetiklendi: {action.upper()} on {current_url}")
                        score_earned = 0.0
                        
                        if action == "read":
                            duration = step.get("duration_seconds", 5)
                            logger.info(f"-> {duration} saniye Okuma (Dwell Time) başlatıldı...")
                            await nav.dwell_on_tweet(exact_selector, is_thread=False)
                            # We override the core wait to strictly follow the UI constraint if provided
                            await asyncio.sleep(duration) 
                            score_earned = 5.0
                            
                        elif action == "like":
                            await nav.execute_algorithmic_engagement(exact_selector, "like")
                            score_earned = 0.5
                            likes_done += 1
                            
                        elif action == "repost":
                            await nav.execute_algorithmic_engagement(exact_selector, "repost")
                            score_earned = 20.0
                            reposts_done += 1
                            
                        elif action == "reply":
                            tone = step.get("tone", "Soru Soran")
                            logger.info(f"-> Smart Reply Üretimi ({tone})...")
                            
                            # Extract actual tweet content from screen
                            target_tweet_content = await nav.get_tweet_text(exact_selector)
                            if not target_tweet_content or len(target_tweet_content) < 5:
                                target_tweet_content = "This is a tweet about software, algorithms, and tech trends."
                            reply_text = gemini.generate_smart_reply(target_tweet_content, persona_config, sentiment_goal=tone)
                            
                            # Limit typing speed based on the slider (simulate WPM)
                            speed = step.get("typing_speed", 25)
                            logger.info(f"   [Klavye Hızı: {speed} WPM] Yazılıyor: {reply_text[:50]}...")
                            
                            await nav.execute_algorithmic_engagement(
                                exact_selector, 
                                "reply", 
                                content=reply_text,
                                typing_speed_wpm=speed
                            )
                            score_earned = 27.0
                            replies_done += 1
                        
                        # 5. Log Action to Database safely
                        if score_earned > 0 and action != "read":
                            try:
                                async with AsyncSessionLocal() as session:
                                    log_entry = ActionLog(
                                        account_id=bot_id,
                                        action_type=action,
                                        target_url=current_url[:255] if current_url else "timeline",
                                        prediction_score_earned=score_earned,
                                        status="success"
                                    )
                                    session.add(log_entry)
                                    await session.commit()
                                    logger.info(f"   [SQL] İşlem veritabanına kaydedildi: {action} (+{score_earned} Score)")
                            except Exception as db_err:
                                logger.error(f"SQL Kayıt hatası: {db_err}")
                                
                        # Remove the temporary ID after interacting
                        try:
                            await nav.page.evaluate(f"(el) => el.removeAttribute('id')", target_element)
                        except:
                            pass
                    
            finally:
                await manager.close()
                import os
                try:
                    os.remove(temp_cookie_path)
                except:
                    pass
                    
            logger.info(f"✅ Otonom zincir {active_bot.username} hesabı kullanılarak başarıyla tamamlandı.")
        
    except Exception as e:
        logger.error(f"Otonom işlem sırasında kritik hata: {e}")

@celery_app.task(name="execute_scheduled_post")
def execute_scheduled_post(post_id: int):
    """
    Executes a post that was scheduled via the AI Scheduler.
    """
    logger.info(f"Executing scheduled post: {post_id}")
    asyncio.run(_async_execute_scheduled_post(post_id))

async def _async_execute_scheduled_post(post_id: int):
    from src.db.database import AsyncSessionLocal
    from src.db.models import ScheduledPost, BotAccount, ActionLog
    from sqlalchemy import select
    
    try:
        async with AsyncSessionLocal() as session:
            stmt = select(ScheduledPost).where(ScheduledPost.id == post_id)
            res = await session.execute(stmt)
            post = res.scalars().first()
            
            if not post:
                logger.error(f"ScheduledPost {post_id} not found in DB.")
                return
                
            bot_stmt = select(BotAccount).where(BotAccount.id == post.bot_id)
            bot_res = await session.execute(bot_stmt)
            active_bot = bot_res.scalars().first()
            
            if not active_bot or not active_bot.session_cookies:
                logger.error(f"BotAccount for ScheduledPost {post_id} missing or invalid.")
                return
                
            cookies = active_bot.session_cookies
            
        import tempfile, json
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as temp_cookie_file:
            json.dump(cookies, temp_cookie_file)
            temp_cookie_path = temp_cookie_file.name
            
        manager = BrowserManager()
        try:
            page = await manager.init_browser()
            await manager.load_cookies(temp_cookie_path)
            
            nav = XNavigator(manager)
            
            media_paths = None
            if post.media_paths:
                try:
                    loaded = json.loads(post.media_paths)
                    media_paths = [m for m in loaded if m]
                except:
                    pass
            
            success = await nav.publish_tweet(post.content, media_paths)
            
            if success:
                async with AsyncSessionLocal() as session:
                    # Log action
                    log_entry = ActionLog(
                        account_id=active_bot.id,
                        action_type="post",
                        target_url="timeline", 
                        prediction_score_earned=30.0,
                        status="success"
                    )
                    session.add(log_entry)
                    
                    # Delete the scheduled post since it's published
                    del_stmt = select(ScheduledPost).where(ScheduledPost.id == post_id)
                    del_res = await session.execute(del_stmt)
                    to_delete = del_res.scalars().first()
                    if to_delete:
                        await session.delete(to_delete)
                        
                    await session.commit()
                logger.info(f"Post {post_id} başarıyla paylaşıldı ve sıradan silindi.")
            else:
                logger.error(f"Post {post_id} paylaşılamadı.")
                
        finally:
            await manager.close()
            import os
            try:
                os.remove(temp_cookie_path)
            except:
                pass
                
    except Exception as e:
        logger.error(f"Scheduled post sırasında hata: {e}")
