"""Timer management for the free time and zen mode sessions"""
import threading
import time
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FreeTimeTimer:
    """Manages the 45-minute free time before zen mode"""

    def __init__(self, duration_seconds: int, on_timeout_callback=None):
        """
        Initialize the timer

        Args:
            duration_seconds: Duration of the free time in seconds
            on_timeout_callback: Function to call when time is up
        """
        self.duration_seconds = duration_seconds
        self.on_timeout_callback = on_timeout_callback
        self.is_running = False
        self.timer_thread = None
        self.remaining_seconds = duration_seconds
        self.start_time = None
        self.pause_time = None

    def start(self):
        """Start the free time timer"""
        if self.is_running:
            logger.warning("Timer is already running")
            return

        self.is_running = True
        self.remaining_seconds = self.duration_seconds
        self.start_time = datetime.now()
        self.pause_time = None

        logger.info(f"Free time timer started for {self.duration_seconds} seconds")

        def run_timer():
            while self.is_running and self.remaining_seconds > 0:
                elapsed = (datetime.now() - self.start_time).total_seconds()
                if self.pause_time:
                    elapsed -= (datetime.now() - self.pause_time).total_seconds()

                self.remaining_seconds = self.duration_seconds - elapsed

                if self.remaining_seconds <= 0:
                    self.is_running = False
                    logger.info("Free time expired - Zen mode activated")
                    if self.on_timeout_callback:
                        self.on_timeout_callback()
                    break

                time.sleep(1)

        self.timer_thread = threading.Thread(target=run_timer, daemon=True)
        self.timer_thread.start()

    def pause(self):
        """Pause the timer"""
        if self.is_running and not self.pause_time:
            self.pause_time = datetime.now()
            logger.info(f"Timer paused with {self.remaining_seconds} seconds remaining")

    def resume(self):
        """Resume the timer"""
        if self.pause_time:
            # Add the paused duration back to start_time
            pause_duration = (datetime.now() - self.pause_time).total_seconds()
            self.start_time += timedelta(seconds=pause_duration)
            self.pause_time = None
            logger.info("Timer resumed")

    def stop(self):
        """Stop the timer"""
        self.is_running = False
        logger.info("Timer stopped")

    def get_remaining_time(self) -> int:
        """Get the remaining time in seconds"""
        return max(0, int(self.remaining_seconds))

    def get_time_display(self) -> str:
        """Get a human-readable display of remaining time"""
        remaining = self.get_remaining_time()
        minutes = remaining // 60
        seconds = remaining % 60
        return f"{minutes:02d}:{seconds:02d}"


class ZenModeTimer:
    """Manages the zen mode session timer"""

    def __init__(self, duration_seconds: int, on_timeout_callback=None):
        """
        Initialize zen mode timer

        Args:
            duration_seconds: Duration of the zen mode session in seconds
            on_timeout_callback: Function to call when time is up
        """
        self.duration_seconds = duration_seconds
        self.on_timeout_callback = on_timeout_callback
        self.is_running = False
        self.timer_thread = None
        self.remaining_seconds = duration_seconds
        self.start_time = None

    def start(self):
        """Start the zen mode timer"""
        if self.is_running:
            logger.warning("Zen mode timer is already running")
            return

        self.is_running = True
        self.remaining_seconds = self.duration_seconds
        self.start_time = datetime.now()

        logger.info(f"Zen mode timer started for {self.duration_seconds} seconds")

        def run_timer():
            while self.is_running and self.remaining_seconds > 0:
                elapsed = (datetime.now() - self.start_time).total_seconds()
                self.remaining_seconds = self.duration_seconds - elapsed

                if self.remaining_seconds <= 0:
                    self.is_running = False
                    logger.info("Zen mode session ended")
                    if self.on_timeout_callback:
                        self.on_timeout_callback()
                    break

                time.sleep(1)

        self.timer_thread = threading.Thread(target=run_timer, daemon=True)
        self.timer_thread.start()

    def stop(self):
        """Stop the zen mode timer"""
        self.is_running = False
        logger.info("Zen mode timer stopped")

    def get_remaining_time(self) -> int:
        """Get the remaining time in seconds"""
        return max(0, int(self.remaining_seconds))

    def get_time_display(self) -> str:
        """Get a human-readable display of remaining time"""
        remaining = self.get_remaining_time()
        minutes = remaining // 60
        seconds = remaining % 60
        return f"{minutes:02d}:{seconds:02d}"
