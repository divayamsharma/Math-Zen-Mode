"""YouTube playlist management using yt-dlp"""
import json
import subprocess
from typing import List, Dict
from config import YOUTUBE_PLAYLIST_URL


class YouTubeManager:
    """Manages YouTube playlist operations"""

    def __init__(self, playlist_url: str = YOUTUBE_PLAYLIST_URL):
        self.playlist_url = playlist_url

    def fetch_playlist_info(self) -> List[Dict]:
        """Fetch all videos from the YouTube playlist using yt-dlp"""
        try:
            # Use yt-dlp to fetch playlist info
            result = subprocess.run(
                [
                    'yt-dlp',
                    '--dump-json',
                    '--flat-playlist',
                    self.playlist_url
                ],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode != 0:
                print(f"Error fetching playlist: {result.stderr}")
                return []

            videos = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    try:
                        data = json.loads(line)
                        # Skip non-video entries
                        if data.get('type') == 'video' or 'id' in data:
                            videos.append({
                                'video_id': data.get('id'),
                                'title': data.get('title', 'Unknown'),
                                'url': f"https://www.youtube.com/watch?v={data.get('id')}",
                                'duration': data.get('duration', 0),
                                'position': len(videos)
                            })
                    except json.JSONDecodeError:
                        continue

            return videos

        except Exception as e:
            print(f"Error fetching playlist: {e}")
            return []

    def get_video_stream_url(self, video_id: str) -> str:
        """Get the direct stream URL for a video"""
        try:
            result = subprocess.run(
                [
                    'yt-dlp',
                    '-f', 'worst[ext=mp4]',  # Get worst quality to minimize bandwidth
                    '-g',  # Get URL only
                    f'https://www.youtube.com/watch?v={video_id}'
                ],
                capture_output=True,
                text=True,
                timeout=20
            )

            if result.returncode == 0:
                return result.stdout.strip()
            else:
                print(f"Error getting stream URL: {result.stderr}")
                return None

        except Exception as e:
            print(f"Error getting stream URL: {e}")
            return None

    def get_video_duration(self, video_id: str) -> int:
        """Get the duration of a video in seconds"""
        try:
            result = subprocess.run(
                [
                    'yt-dlp',
                    '--dump-json',
                    f'https://www.youtube.com/watch?v={video_id}'
                ],
                capture_output=True,
                text=True,
                timeout=20
            )

            if result.returncode == 0:
                data = json.loads(result.stdout)
                return data.get('duration', 0)
            return 0

        except Exception as e:
            print(f"Error getting video duration: {e}")
            return 0
