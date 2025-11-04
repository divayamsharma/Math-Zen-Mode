"""Configuration for Zen Mode application"""
import os
from pathlib import Path

# YouTube Playlist
YOUTUBE_PLAYLIST_URL = "https://youtube.com/playlist?list=PL4C9296DF81B9EF13&si=b_LkZpLBLSbdLI0-"

# Timings (in seconds)
FREE_TIME_DURATION = 45 * 60  # 45 minutes
ZEN_MODE_CHECK_INTERVAL = 60  # Check every minute if we should lock
MAX_ZEN_SESSION_DURATION = 45 * 60  # 45 minutes max lock

# Schedule
START_TIME = "18:00"  # 6 PM

# Database
DB_PATH = Path(os.path.expanduser("~/.zen-mode/zen_mode.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Data directory
DATA_DIR = Path(os.path.expanduser("~/.zen-mode"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Kill Switch Options (all are active simultaneously):
# - Cmd+Q (macOS preferred - standard quit)
# - Ctrl+Alt+X (universal)
# - Esc (emergency escape)
KILL_SWITCH_KEYS = ["cmd+q", "ctrl+alt+x", "escape"]
