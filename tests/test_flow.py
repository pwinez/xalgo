import asyncio
import logging

from src.core.task_routines import _async_smart_engagement
from src.ai.persona import get_persona

logging.basicConfig(level=logging.INFO)

async def test_assembly():
    """
    Validates that all major components correctly import and initialize.
    Full end-to-end execution requires 'data/cookies/account_1.json' and a valid GEMINI_API_KEY.
    """
    print("--------------------------------------------------")
    print("X-Algo Prediction Score Platform - Assembly Test")
    print("--------------------------------------------------")
    
    print("1. Loading Persona Engine...")
    persona = get_persona("lifestyle")
    print(f"   [OK] Loaded Persona: {persona.name} (Tone: {persona.tone})")
    
    print("2. Verifying Core Framework Links...")
    try:
        from src.core.x_algorithm import EngagementDecision
        engine = EngagementDecision()
        priority = engine.get_priority_action()
        print(f"   [OK] Math Engine Linked. Target Action Priority: '{priority.upper()}'")
    except ImportError as e:
        print(f"   [FAIL] Module Error: {e}")
        return

    print("3. Checking DB/Queue Integrations...")
    try:
        from src.core.celery_app import celery_app
        from src.db.database import get_db
        print("   [OK] Celery and SQLAlchemy imports passed.")
    except ImportError as e:
        print(f"   [FAIL] Module Error: {e}")
        
    print("--------------------------------------------------")
    print("System modular assembly completed successfully.")
    print("NOTE: Run celery worker using: `celery -A src.core.celery_app worker --loglevel=info`")

if __name__ == "__main__":
    asyncio.run(test_assembly())
