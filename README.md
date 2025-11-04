# Zen Mode Application

A personal productivity and wellness application that enforces focused work time with guided meditation videos.

## Features

- **Daily Scheduling**: Starts automatically at 6 PM
- **Free Time**: 45 minutes to do whatever you want on your PC
- **Zen Mode**: Full-screen, locked-down video playback after free time expires
- **Video Tracking**: Continues videos from where you left off
- **Playlist Management**: Uses YouTube playlists for meditation/calm content
- **Kill Switch**: Press `Ctrl+Alt+X` to temporarily exit zen mode

## Installation

### Prerequisites

1. **Python 3.8+**
2. **yt-dlp**: For YouTube playlist fetching
   ```bash
   pip install yt-dlp
   ```

3. **mpv**: Video player
   ```bash
   brew install mpv
   ```

4. **PyQt5**: For the UI
   ```bash
   pip install PyQt5
   ```

### Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Make main.py executable:
   ```bash
   chmod +x main.py
   ```

3. (Optional) Create a launch script or systemd timer for daily startup

## Usage

### Start the Application

```bash
python main.py
```

The application will:
1. Start running in the background
2. Monitor for 6 PM daily
3. At 6 PM:
   - Fetch the YouTube playlist (if needed)
   - Show free time for 45 minutes
   - Activate zen mode after free time expires

### Manual Testing

To test without waiting until 6 PM:

```python
from main import ZenModeApp

app = ZenModeApp()
app.start_application()
# Manually trigger
app.scheduler.trigger_now()
```

## Configuration

Edit `config.py` to customize:

- `YOUTUBE_PLAYLIST_URL`: Change the playlist URL
- `FREE_TIME_DURATION`: Change the free time length (in seconds)
- `START_TIME`: Change when zen mode starts (default: 18:00)
- `MAX_ZEN_SESSION_DURATION`: Max zen mode duration (default: 45 minutes)

## How It Works

### Workflow

1. **6 PM Trigger**: Application wakes up and initializes
2. **Playlist Fetching**: If no videos in database, fetches YouTube playlist
3. **Free Time (45 min)**: You can use your PC freely
4. **Zen Mode**:
   - Video player launches in full-screen
   - PC is locked down (limited interactions)
   - Plays one video from the playlist
   - Continues from previous position if incomplete

### Video Tracking

Videos are tracked in a SQLite database (`~/.zen-mode/zen_mode.db`):

- **Video ID**: YouTube video ID
- **Title**: Video title
- **Duration**: Video length in seconds
- **Current Timestamp**: Where you left off
- **Completion Status**: Whether the video is fully watched

### Video Continuation Rules

- If a video is **not completed** after 45 minutes:
  - Player stops at 45 minutes
  - Next day, video resumes from that timestamp
  - The same video plays again until fully watched

- If a video is **completed**:
  - Next day, the next video in the playlist plays

## Kill Switch

### Emergency Exit Options

Choose any of these keyboard shortcuts to exit zen mode:

| Shortcut | Platform | Action |
|----------|----------|--------|
| **`Cmd+Q`** | macOS (Preferred) | Quit zen mode (Mac standard) |
| **`Ctrl+Alt+X`** | All Platforms | Exit zen mode |
| **`Esc`** | All Platforms | Emergency escape |

When activated, the kill switch will:
- Stop the video player
- Close zen mode
- Return to normal PC usage
- Save video progress

**Note**: This is a temporary solution. More controls will be added later.

## Data Storage

All data is stored in `~/.zen-mode/`:

```
~/.zen-mode/
├── zen_mode.db          # SQLite database with video tracking
└── (logs and temp files)
```

## Troubleshooting

### Video player not starting

Make sure `mpv` is installed:
```bash
brew install mpv
```

If it doesn't work, check the logs:
```bash
tail -f /tmp/zen_mode.log
```

### Playlist not fetching

- Verify the YouTube playlist URL is correct
- Check internet connection
- Verify `yt-dlp` is installed and up to date:
  ```bash
  pip install --upgrade yt-dlp
  ```

### Database errors

To reset the database:
```python
from video_tracker import VideoTracker

tracker = VideoTracker()
tracker.clear_all_data()
```

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Cmd+Q` | Exit zen mode (macOS preferred) |
| `Ctrl+Alt+X` | Exit zen mode (universal) |
| `Esc` | Emergency escape |

## Future Features

- [ ] Additional kill switch options
- [ ] Customizable zen mode content
- [ ] Statistics and tracking dashboard
- [ ] Notifications for free time ending
- [ ] Custom video recommendations
- [ ] Ability to skip videos
- [ ] Sound/notifications

## License

Personal use only

## Support

For issues, check:
1. `/tmp/zen_mode.log` - Application logs
2. `~/.zen-mode/zen_mode.db` - Database integrity
3. System requirements (Python 3.8+, mpv, yt-dlp)
