from celery import Celery
import os
from src.core.config import config

# Redis acts as our speedy message broker and results backend
REDIS_URL = config.REDIS_URL

celery_app = Celery(
    "xalgo_worker",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=['src.core.task_routines']
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    
    # Strict rate limitation backup to ensure we don't spam if a script loops out of control
    task_default_rate_limit=config.CELERY_TASK_RATE_LIMIT, 
    
    # Prevent tasks from hanging indefinitely (e.g., stuck browser page)
    task_time_limit=config.CELERY_TASK_TIME_LIMIT, 
    task_soft_time_limit=config.CELERY_TASK_SOFT_TIME_LIMIT
)
