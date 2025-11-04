"""Scheduler for running the zen mode application at 6 PM daily"""
import schedule
import time
import threading
from datetime import datetime
from config import START_TIME
from video_tracker import VideoTracker
from youtube_manager import YouTubeManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DailyScheduler:
    """Manages daily scheduling for the zen mode application"""

    def __init__(self, on_time_callback=None):
        """
        Initialize the scheduler

        Args:
            on_time_callback: Function to call when it's time to start (6 PM)
        """
        self.on_time_callback = on_time_callback
        self.is_running = False
        self.scheduler_thread = None

    def schedule_daily_task(self):
        """Schedule the daily task at 6 PM"""
        schedule.every().day.at(START_TIME).do(self._trigger_zen_mode)
        logger.info(f"Scheduled daily task at {START_TIME}")

    def _trigger_zen_mode(self):
        """Callback function when it's time to start zen mode"""
        logger.info(f"Zen mode triggered at {datetime.now()}")

        # Reset the daily flag
        tracker = VideoTracker()
        tracker.reset_daily_flag()

        # Get the next unwatched video
        video = tracker.get_next_unwatched_video()

        if not video:
            # No more videos, fetch new playlist
            logger.info("No unwatched videos found. Fetching playlist...")
            yt_manager = YouTubeManager()
            playlist_videos = yt_manager.fetch_playlist_info()

            if playlist_videos:
                # Clear old data and add new videos
                tracker.clear_all_data()
                for idx, vid in enumerate(playlist_videos):
                    tracker.add_video(
                        vid['video_id'],
                        vid['title'],
                        vid.get('duration', 0),
                        vid['url'],
                        idx
                    )
                logger.info(f"Added {len(playlist_videos)} videos to tracker")

                # Get the first video
                video = tracker.get_next_unwatched_video()

        if video:
            tracker.set_video_as_today(video['video_id'])

        # Call the callback
        if self.on_time_callback:
            self.on_time_callback()

    def start(self):
        """Start the scheduler in a background thread"""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return

        self.is_running = True
        self.schedule_daily_task()

        def run_scheduler():
            logger.info("Scheduler started")
            while self.is_running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            logger.info("Scheduler stopped")

        self.scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        self.scheduler_thread.start()
        logger.info("Scheduler thread started")

    def stop(self):
        """Stop the scheduler"""
        self.is_running = False
        logger.info("Scheduler stop requested")

    def trigger_now(self):
        """Trigger zen mode immediately (useful for testing)"""
        logger.info("Manually triggering zen mode")
        self._trigger_zen_mode()

    def get_next_run_time(self):
        """Get the next scheduled run time"""
        for job in schedule.get_jobs():
            return job.next_run
        return None
