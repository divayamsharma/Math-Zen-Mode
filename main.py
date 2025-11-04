#!/usr/bin/env python3
"""
Zen Mode Application - Daily PC lockdown with YouTube meditation videos

Features:
- Starts at 6 PM daily
- 45 minutes free time
- Zen mode: Full-screen video player with PC lockdown
- Video progress tracking across sessions
- Kill switch (Ctrl+Alt+X) to exit temporarily
"""

import sys
import logging
from datetime import datetime
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt5.QtCore import Qt, QTimer

from scheduler import DailyScheduler
from timer import FreeTimeTimer
from config import FREE_TIME_DURATION
from video_tracker import VideoTracker
from youtube_manager import YouTubeManager
from zen_mode_ui import ZenModeWindow

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/zen_mode.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ZenModeApp(QMainWindow):
    """Main application controller"""

    def __init__(self):
        super().__init__()
        self.scheduler = None
        self.free_time_timer = None
        self.zen_mode_window = None
        self.tracker = VideoTracker()
        self.yt_manager = YouTubeManager()

        logger.info("Zen Mode Application initialized")

    def start_application(self):
        """Start the zen mode application"""
        logger.info("Starting Zen Mode Application")

        # Initialize scheduler
        self.scheduler = DailyScheduler(on_time_callback=self.on_scheduled_time)
        self.scheduler.start()

        logger.info(f"Next scheduled time: {self.scheduler.get_next_run_time()}")

    def on_scheduled_time(self):
        """Called when it's 6 PM (scheduled time)"""
        logger.info("=== SCHEDULED TIME REACHED (6 PM) ===")

        # Initialize playlist if empty
        videos = self.tracker.get_all_videos()
        if not videos:
            logger.info("No videos in database. Fetching playlist...")
            self._fetch_and_store_playlist()

        # Start free time timer
        self.start_free_time()

    def _fetch_and_store_playlist(self):
        """Fetch and store the playlist"""
        try:
            logger.info("Fetching YouTube playlist...")
            playlist_videos = self.yt_manager.fetch_playlist_info()

            if playlist_videos:
                logger.info(f"Found {len(playlist_videos)} videos")

                for video in playlist_videos:
                    # Get video duration
                    duration = self.yt_manager.get_video_duration(video['video_id'])
                    if duration == 0:
                        duration = video.get('duration', 0)

                    # Add to tracker
                    self.tracker.add_video(
                        video['video_id'],
                        video['title'],
                        duration,
                        video['url'],
                        video['position']
                    )

                logger.info(f"Stored {len(playlist_videos)} videos in database")
            else:
                logger.error("Could not fetch playlist")

        except Exception as e:
            logger.error(f"Error fetching playlist: {e}")

    def start_free_time(self):
        """Start the 45-minute free time before zen mode"""
        logger.info("Starting 45-minute free time")

        self.free_time_timer = FreeTimeTimer(
            FREE_TIME_DURATION,
            on_timeout_callback=self.on_free_time_expired
        )
        self.free_time_timer.start()

        # Log remaining time periodically
        def log_time():
            remaining = self.free_time_timer.get_time_display()
            if int(self.free_time_timer.get_remaining_time()) % 300 == 0:  # Every 5 minutes
                logger.info(f"Free time remaining: {remaining}")

        timer = QTimer()
        timer.timeout.connect(log_time)
        timer.start(30000)  # Check every 30 seconds

    def on_free_time_expired(self):
        """Called when 45-minute free time expires"""
        logger.info("=== FREE TIME EXPIRED - ENTERING ZEN MODE ===")

        # Mark video as today's video
        video = self.tracker.get_next_unwatched_video()
        if video:
            self.tracker.set_video_as_today(video['video_id'])
            logger.info(f"Starting video: {video['title']}")

            # Launch zen mode
            self.start_zen_mode()
        else:
            logger.warning("No video available for zen mode")

    def start_zen_mode(self):
        """Launch zen mode window"""
        try:
            # Create and show zen mode window
            self.zen_mode_window = ZenModeWindow()
            self.zen_mode_window.start_zen_session()

        except Exception as e:
            logger.error(f"Error starting zen mode: {e}")

    def stop_application(self):
        """Stop the application"""
        logger.info("Stopping Zen Mode Application")

        if self.scheduler:
            self.scheduler.stop()

        if self.free_time_timer and self.free_time_timer.is_running:
            self.free_time_timer.stop()

        if self.zen_mode_window:
            self.zen_mode_window.close()

        logger.info("Application stopped")


def main():
    """Main entry point"""
    logger.info("=" * 50)
    logger.info("Zen Mode Application Starting")
    logger.info("=" * 50)

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    zen_app = ZenModeApp()
    zen_app.start_application()

    logger.info("Application is running. Will trigger at 6 PM daily.")
    logger.info("To test, call: zen_app.scheduler.trigger_now()")

    # Keep the app running
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
