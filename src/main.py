import os
import sys
from dotenv import load_dotenv

# Load environment logic BEFORE anything else
load_dotenv()

# Ensure the working directory is in the path to resolve 'src.' module imports
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from src.ui.main_window import launch_gui
from src.core.logger import app_logger

if __name__ == "__main__":
    app_logger.info("Initializing X-Algorithm Native Desktop Environment...")
    launch_gui()
