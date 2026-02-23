from datetime import datetime, timedelta
import random

from src.core.x_algorithm import TEST_DISTRIBUTION_MINUTES_MIN, TEST_DISTRIBUTION_MINUTES_MAX

def calculate_engagement_target_time(tweet_published_at: datetime) -> datetime:
    """
    Calculates the exact timestamp an engagement should be executed 
    to fall perfectly within the 30-60 minute "Test Distribution" phase window.
    Engaging within this window ensures max algorithm weight.
    """
    delay_minutes = random.uniform(TEST_DISTRIBUTION_MINUTES_MIN, TEST_DISTRIBUTION_MINUTES_MAX)
    return tweet_published_at + timedelta(minutes=delay_minutes)

def get_celery_countdown_seconds(tweet_published_at: datetime, now: datetime = None) -> float:
    """
    Returns the number of seconds to delay execution (e.g. for Celery `countdown` arg).
    If the current time is already past the optimal window, returns 0 if still within limit,
    or raises an exception if the window was missed completely (to save API/Proxy resources).
    """
    if now is None:
        now = datetime.now()
        
    target_time = calculate_engagement_target_time(tweet_published_at)
    delay = (target_time - now).total_seconds()
    
    if delay < 0:
        # Check if we are still within the MAX window theoretically
        max_valid_time = tweet_published_at + timedelta(minutes=TEST_DISTRIBUTION_MINUTES_MAX)
        if now > max_valid_time:
             # Window missed completely. From an algo perspective, engagement here has hugely diminishing returns.
             # In a real app we might just skip it entirely to preserve our account's 'reply multiplier' value.
             raise ValueError("Test Distribution window completely missed. Skipping high-priority engagement.")
        return 0.0 # Execute immediately if we are past target but inside window
        
    return delay
