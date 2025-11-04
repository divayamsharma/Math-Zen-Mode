#!/usr/bin/env python3
"""
Test script for Zen Mode Application

This script allows you to test the application without waiting until 6 PM
"""

import sys
import argparse
from video_tracker import VideoTracker
from youtube_manager import YouTubeManager
from timer import FreeTimeTimer, ZenModeTimer
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_database():
    """Test the database functionality"""
    print("\n=== Testing Database ===")

    tracker = VideoTracker()

    # Test add video
    print("Adding test video...")
    tracker.add_video(
        "dQw4w9WgXcQ",
        "Test Video",
        300,
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        0
    )
    print("✓ Video added")

    # Test get all videos
    print("Fetching all videos...")
    videos = tracker.get_all_videos()
    print(f"✓ Found {len(videos)} videos")
    for v in videos:
        print(f"  - {v['title']} ({v['duration']}s)")

    # Test update progress
    print("Updating video progress...")
    tracker.update_video_progress("dQw4w9WgXcQ", 150, 2.5)
    print("✓ Progress updated")

    # Test get current video
    print("Getting current video...")
    tracker.set_video_as_today("dQw4w9WgXcQ")
    current = tracker.get_current_video()
    if current:
        print(f"✓ Current video: {current['title']} at {current['current_timestamp']}s")
    else:
        print("✗ No current video")


def test_youtube():
    """Test YouTube functionality"""
    print("\n=== Testing YouTube Integration ===")

    yt = YouTubeManager()

    # Test fetch playlist
    print("Fetching YouTube playlist...")
    print("(This may take a moment...)")

    videos = yt.fetch_playlist_info()

    if videos:
        print(f"✓ Found {len(videos)} videos in playlist")
        print("\nFirst 3 videos:")
        for v in videos[:3]:
            print(f"  - {v['title']} ({v.get('duration', 'Unknown')}s)")
            print(f"    URL: {v['url']}")
    else:
        print("✗ Could not fetch playlist")
        print("  Check your internet connection and playlist URL")


def test_timers():
    """Test timer functionality"""
    print("\n=== Testing Timers ===")

    # Test free time timer (short duration for testing)
    print("Testing 10-second free time timer...")
    timer_ended = False

    def on_timeout():
        nonlocal timer_ended
        timer_ended = True
        print("✓ Timer timed out!")

    timer = FreeTimeTimer(10, on_timeout_callback=on_timeout)
    timer.start()

    print("Starting timer...")
    for i in range(12):
        remaining = timer.get_time_display()
        print(f"  Time remaining: {remaining}")
        time.sleep(1)

    if timer_ended:
        print("✓ Free time timer works correctly")
    else:
        print("✗ Free time timer did not timeout")


def test_reset_database():
    """Reset the database"""
    print("\n=== Resetting Database ===")

    response = input("Are you sure? This will delete all saved video progress. (yes/no): ")
    if response.lower() == "yes":
        tracker = VideoTracker()
        tracker.clear_all_data()
        print("✓ Database cleared")
    else:
        print("✗ Cancelled")


def test_trigger_zen_mode():
    """Manually trigger zen mode"""
    print("\n=== Triggering Zen Mode ===")

    from main import ZenModeApp
    from PyQt5.QtWidgets import QApplication

    # Initialize playlist
    print("Initializing playlist...")
    tracker = VideoTracker()
    videos = tracker.get_all_videos()

    if not videos:
        print("Fetching playlist from YouTube...")
        yt = YouTubeManager()
        playlist_videos = yt.fetch_playlist_info()

        if playlist_videos:
            tracker.clear_all_data()
            for idx, v in enumerate(playlist_videos):
                tracker.add_video(
                    v['video_id'],
                    v['title'],
                    v.get('duration', 0),
                    v['url'],
                    idx
                )
            print(f"✓ Added {len(playlist_videos)} videos")
        else:
            print("✗ Could not fetch playlist")
            return

    # Trigger zen mode
    print("Triggering zen mode...")
    print("(Press Ctrl+Alt+X to exit)")

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    zen_app = ZenModeApp()
    zen_app.on_scheduled_time()  # Skip free time timer, go straight to zen mode


def show_video_status():
    """Show current video status"""
    print("\n=== Video Status ===")

    tracker = VideoTracker()

    # Get current video
    current = tracker.get_current_video()
    if current:
        print(f"Current video: {current['title']}")
        print(f"  Duration: {current['duration']}s")
        print(f"  Progress: {current['current_timestamp']}s")
        print(f"  Completed: {'Yes' if current['is_completed'] else 'No'}")
    else:
        print("No current video")

    # Get next unwatched
    next_video = tracker.get_next_unwatched_video()
    if next_video:
        print(f"\nNext video: {next_video['title']}")
        print(f"  Duration: {next_video['duration']}s")
        print(f"  Progress: {next_video['current_timestamp']}s")
    else:
        print("\nNo unwatched videos remaining")

    # List all videos
    all_videos = tracker.get_all_videos()
    print(f"\nTotal videos: {len(all_videos)}")
    print("Completed videos:")
    for v in all_videos:
        if v['is_completed']:
            print(f"  ✓ {v['title']}")


def main():
    parser = argparse.ArgumentParser(description="Test Zen Mode Application")
    parser.add_argument(
        "test",
        nargs="?",
        choices=["database", "youtube", "timers", "reset", "zen", "status", "all"],
        default="all",
        help="Test to run"
    )

    args = parser.parse_args()

    tests = {
        "database": test_database,
        "youtube": test_youtube,
        "timers": test_timers,
        "reset": test_reset_database,
        "zen": test_trigger_zen_mode,
        "status": show_video_status,
    }

    if args.test == "all":
        print("=" * 50)
        print("ZEN MODE APPLICATION - TEST SUITE")
        print("=" * 50)

        try:
            test_database()
            test_youtube()
            test_timers()
            show_video_status()
        except Exception as e:
            print(f"✗ Test failed: {e}")
            import traceback
            traceback.print_exc()

        print("\n" + "=" * 50)
        print("TESTS COMPLETED")
        print("=" * 50)

    else:
        test_func = tests.get(args.test)
        if test_func:
            try:
                test_func()
            except Exception as e:
                print(f"✗ Test failed: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"Unknown test: {args.test}")


if __name__ == "__main__":
    main()
