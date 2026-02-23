import os
from dotenv import load_dotenv

# Load env vars once at the start
load_dotenv()

class Config:
    # -------------------------------------------------------------
    # General Application Settings
    # -------------------------------------------------------------
    APP_NAME = "X-Algo Core"
    APP_VERSION = "v2.0.0-pro"

    # -------------------------------------------------------------
    # AI / Gemini Settings
    # -------------------------------------------------------------
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    VISION_MODEL_NAME = os.getenv("VISION_MODEL_NAME", "gemini-1.5-pro")

    # -------------------------------------------------------------
    # Redis / Celery Settings
    # -------------------------------------------------------------
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_TASK_RATE_LIMIT = os.getenv("CELERY_TASK_RATE_LIMIT", "15/m")
    CELERY_TASK_TIME_LIMIT = int(os.getenv("CELERY_TASK_TIME_LIMIT", "600"))
    CELERY_TASK_SOFT_TIME_LIMIT = int(os.getenv("CELERY_TASK_SOFT_TIME_LIMIT", "500"))

    # -------------------------------------------------------------
    # Browser / Playwright Settings
    # -------------------------------------------------------------
    PROXY_DEFAULT = os.getenv("PROXY_DEFAULT", None)
    
config = Config()
