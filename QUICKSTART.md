# Quick Start Guide

## 1. Installation

### Step 1: Install System Dependencies

```bash
# Install mpv video player
brew install mpv

# Install yt-dlp for YouTube support
brew install yt-dlp
```

### Step 2: Install Python Dependencies

```bash
cd zen-mode-app
pip install -r requirements.txt
```

Alternatively:
```bash
pip install PyQt5 schedule yt-dlp requests pydantic
```

### Step 3: Verify Installation

Test that everything works:
```bash
python test_app.py
```

This will run all tests including:
- Database functionality
- YouTube playlist fetching
- Timer functionality
- Video status

## 2. Start the Application

```bash
python main.py
```

The application will:
- Start running in the background
- Wait until 6 PM
- At 6 PM, it will give you 45 minutes free time
- After 45 minutes, it will launch zen mode with a video

## 3. Testing Without Waiting

To test immediately without waiting until 6 PM:

### Option A: Run Zen Mode Immediately
```bash
python test_app.py zen
```

### Option B: Check Video Status
```bash
python test_app.py status
```

### Option C: Fetch Playlist
```bash
python test_app.py youtube
```

## 4. Emergency Exit

Use any of these keyboard shortcuts to exit zen mode immediately:

- **`Cmd+Q`** (macOS preferred - standard quit shortcut)
- **`Ctrl+Alt+X`** (universal)
- **`Esc`** (emergency escape)

## 5. Configuration

Edit `config.py` to customize:

```python
# Change start time (default 6 PM)
START_TIME = "18:00"

# Change free time duration (in seconds, default 45 minutes)
FREE_TIME_DURATION = 45 * 60

# Change YouTube playlist URL
YOUTUBE_PLAYLIST_URL = "your_playlist_url_here"
```

## 6. Check Logs

View application logs:
```bash
tail -f /tmp/zen_mode.log
```

## Common Issues

### mpv not found
```bash
brew install mpv
```

### yt-dlp not working
```bash
pip install --upgrade yt-dlp
```

### Database errors
Reset the database:
```bash
python test_app.py reset
```

## File Structure

```
zen-mode-app/
├── main.py              # Main application entry point
├── config.py            # Configuration settings
├── scheduler.py         # Daily scheduler (6 PM)
├── timer.py             # Timer management
├── video_tracker.py     # Database for video progress
├── youtube_manager.py   # YouTube integration
├── zen_mode_ui.py       # Full-screen zen mode UI
├── test_app.py          # Testing utilities
├── requirements.txt     # Python dependencies
├── README.md            # Full documentation
└── QUICKSTART.md        # This file
```

## Data Storage

All application data is stored in:
```
~/.zen-mode/zen_mode.db  # SQLite database
```

To view database contents:
```bash
sqlite3 ~/.zen-mode/zen_mode.db
.tables
SELECT * FROM videos;
```

## Next Steps

1. ✓ Install dependencies
2. ✓ Run tests
3. ✓ Start main application
4. ✓ Wait until 6 PM or manually trigger with `test_app.py zen`
5. Enjoy zen mode!

## Features

- ✓ Daily automatic start at 6 PM
- ✓ 45-minute free time timer
- ✓ Full-screen zen mode with video playback
- ✓ Video progress tracking
- ✓ Continues videos from where you left off
- ✓ Kill switch (Ctrl+Alt+X) to exit
- ⏳ More features coming soon (customizable content, statistics, notifications)

## Need Help?

1. Check `/tmp/zen_mode.log` for detailed logs
2. Run tests: `python test_app.py`
3. Reset database if corrupted: `python test_app.py reset`
4. Verify YouTube playlist URL is accessible
