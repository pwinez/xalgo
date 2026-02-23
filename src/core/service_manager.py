import subprocess
import sys
import logging
import threading
import psutil
logger = logging.getLogger("ServiceManager")

def _stream_output(pipe, log_level):
    try:
        for line in iter(pipe.readline, ''):
            line = line.strip()
            if line:
                # Celery normally pushes all logs (even INFO) to stderr. 
                # We check the actual log text to decide if it's a real error.
                if "ERROR/" in line or "CRITICAL/" in line or "Traceback" in line:
                    logger.error(f"[Celery Worker] {line}")
                else:
                    logger.info(f"[Celery Worker] {line}")
    except Exception:
        pass

class ServiceManager:
    """
    Manages background services like the Celery worker independently from the UI layout code.
    Prevents tight coupling and provides a cleaner stop/start interface.
    """
    def __init__(self):
        self.celery_process = None

    def _kill_ghost_workers(self):
        """Scans for and forcefully terminates any orphaned Celery processes to prevent unwanted ghost tasks."""
        logger.info("Scanning for ghost Celery background processes...")
        killed_count = 0
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = proc.info.get('cmdline')
                    name = proc.info.get('name', '').lower()
                    
                    if cmdline and name:
                        # Find python processes running celery
                        cmd_str = ' '.join(cmdline).lower()
                        if ('python' in name or 'python.exe' in name) and 'celery' in cmd_str:
                            # Avoid killing the main app if it happens to have celery in its path somehow
                            if 'worker' in cmd_str or 'purge' in cmd_str:
                                proc.kill()
                                killed_count += 1
                                logger.warning(f"Killed ghost Celery process PID {proc.info['pid']}")
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
            if killed_count > 0:
                logger.info(f"Successfully cleaned up {killed_count} ghost Celery worker(s).")
            else:
                logger.info("No ghost processes found. System is clean.")
        except Exception as e:
            logger.error(f"Error while scanning for ghost processes: {e}")

    def start_celery_worker(self):
        """Starts the Celery worker process."""
        if self.celery_process is not None:
            logger.warning("Celery process stringly seems running. Trying to clean up first.")
            self.stop_all()

        logger.info("Starting background worker (Celery)...")
        try:
            # Step 0: Kill any old ghost processes
            self._kill_ghost_workers()
            
            CREATE_NO_WINDOW = 0x08000000 if sys.platform == 'win32' else 0
            
            # Step 1: Purge any existing unfinished tasks from previous runs
            logger.info("Purging hanging background tasks from previous sessions...")
            try:
                import redis
                from src.core.config import config
                r = redis.from_url(config.REDIS_URL)
                r.flushdb()
            except Exception as e:
                logger.warning(f"Failed to clear Redis queue. Ghost tasks might resume: {e}")
                
            subprocess.run(
                ["python", "-m", "celery", "-A", "src.core.celery_app", "purge", "-f"],
                creationflags=CREATE_NO_WINDOW,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            # Step 2: Start the fresh worker
            # Use 'python -m celery' to avoid PATH resolution issues on Windows
            self.celery_process = subprocess.Popen(
                ["python", "-m", "celery", "-A", "src.core.celery_app", "worker", "-l", "info", "-P", "solo"],
                creationflags=CREATE_NO_WINDOW,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            
            # Start threads to stream output to main GUI logger
            threading.Thread(target=_stream_output, args=(self.celery_process.stdout, logging.INFO), daemon=True).start()
            threading.Thread(target=_stream_output, args=(self.celery_process.stderr, logging.ERROR), daemon=True).start()
            
            logger.info("Celery worker started successfully.")
        except Exception as e:
            logger.error(f"Failed to start background worker: {e}", exc_info=True)

    def stop_all(self):
        """Terminates all managed background processes."""
        if self.celery_process:
            logger.info("Terminating Celery background worker...")
            try:
                if sys.platform == 'win32':
                    subprocess.run(
                        ['taskkill', '/F', '/T', '/PID', str(self.celery_process.pid)],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                    )
                else:
                    self.celery_process.terminate()
                    self.celery_process.wait(timeout=5)
                logger.info("Celery worker terminated.")
            except Exception as e:
                logger.error(f"Error terminating Celery process: {e}")
            finally:
                self.celery_process = None
