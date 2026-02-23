import logging
import sys

def setup_logger():
    """
    Configures a unified root logger for the application.
    Output goes to stdout to avoid conflicting with qt console outputs natively.
    """
    # Create a custom formatter
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Custom Filter to block noise
    class SmartConsoleFilter(logging.Filter):
        def filter(self, record):
            if record.levelno < logging.WARNING:
                msg_lower = record.getMessage().lower()
                whitelist = [
                    "sıradaki hesap", "gerçek operasyon", "kotalar:", "kotalar",
                    "timeline organik", "eylem tetiklendi", "okuma (dwell time)", 
                    "işlem veritabanına kaydedildi", "yazılıyor", "[klavye", 
                    "tahmini süre", "başarıyla dolduruldu", "sistem başlatıldı"
                ]
                
                # Allow specifically whitelisted INFO messages
                if not any(w in msg_lower for w in whitelist):
                    return False
            return True

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(SmartConsoleFilter())

    # Root Logger Setup
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        root_logger.setLevel(logging.INFO)
        root_logger.addHandler(console_handler)

    return root_logger

# Singleton-like initialized logger
app_logger = setup_logger()
