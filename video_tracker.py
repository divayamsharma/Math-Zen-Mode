"""Video progress tracking system using SQLite"""
import sqlite3
from datetime import datetime
from pathlib import Path
from config import DB_PATH


class VideoTracker:
    """Manages video progress tracking in a SQLite database"""

    def __init__(self):
        self.db_path = DB_PATH
        self._init_db()

    def _init_db(self):
        """Initialize database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Videos table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS videos (
                    id INTEGER PRIMARY KEY,
                    video_id TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    duration INTEGER NOT NULL,
                    url TEXT NOT NULL,
                    position_in_playlist INTEGER NOT NULL,
                    date_added TEXT NOT NULL
                )
            ''')

            # Progress table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS progress (
                    id INTEGER PRIMARY KEY,
                    video_id TEXT NOT NULL,
                    current_timestamp INTEGER DEFAULT 0,
                    is_completed BOOLEAN DEFAULT 0,
                    last_watched TEXT NOT NULL,
                    watched_today BOOLEAN DEFAULT 0,
                    FOREIGN KEY (video_id) REFERENCES videos(video_id)
                )
            ''')

            # Session history
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY,
                    video_id TEXT NOT NULL,
                    watched_minutes REAL NOT NULL,
                    session_date TEXT NOT NULL,
                    FOREIGN KEY (video_id) REFERENCES videos(video_id)
                )
            ''')

            conn.commit()

    def add_video(self, video_id: str, title: str, duration: int, url: str, position: int):
        """Add a video to the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO videos (video_id, title, duration, url, position_in_playlist, date_added)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (video_id, title, duration, url, position, datetime.now().isoformat()))

                # Create progress entry
                cursor.execute('''
                    INSERT INTO progress (video_id, last_watched)
                    VALUES (?, ?)
                ''', (video_id, datetime.now().isoformat()))

                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def get_current_video(self) -> dict:
        """Get the current video being watched"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT v.id, v.video_id, v.title, v.duration, v.url,
                       p.current_timestamp, p.is_completed
                FROM videos v
                JOIN progress p ON v.video_id = p.video_id
                WHERE p.watched_today = 1
                LIMIT 1
            ''')

            row = cursor.fetchone()
            if row:
                return {
                    'db_id': row[0],
                    'video_id': row[1],
                    'title': row[2],
                    'duration': row[3],
                    'url': row[4],
                    'current_timestamp': row[5],
                    'is_completed': bool(row[6])
                }
            return None

    def get_next_unwatched_video(self) -> dict:
        """Get the next unwatched video in the playlist"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT v.id, v.video_id, v.title, v.duration, v.url,
                       p.current_timestamp, p.is_completed
                FROM videos v
                JOIN progress p ON v.video_id = p.video_id
                WHERE p.is_completed = 0
                ORDER BY v.position_in_playlist ASC
                LIMIT 1
            ''')

            row = cursor.fetchone()
            if row:
                return {
                    'db_id': row[0],
                    'video_id': row[1],
                    'title': row[2],
                    'duration': row[3],
                    'url': row[4],
                    'current_timestamp': row[5],
                    'is_completed': bool(row[6])
                }
            return None

    def update_video_progress(self, video_id: str, timestamp: int, watched_minutes: float = None):
        """Update the current timestamp for a video"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Update timestamp
            cursor.execute('''
                UPDATE progress
                SET current_timestamp = ?, last_watched = ?
                WHERE video_id = ?
            ''', (timestamp, datetime.now().isoformat(), video_id))

            # Log session
            if watched_minutes is not None:
                cursor.execute('''
                    INSERT INTO sessions (video_id, watched_minutes, session_date)
                    VALUES (?, ?, ?)
                ''', (video_id, watched_minutes, datetime.now().isoformat()))

            conn.commit()

    def mark_video_completed(self, video_id: str):
        """Mark a video as completed"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE progress
                SET is_completed = 1, last_watched = ?
                WHERE video_id = ?
            ''', (datetime.now().isoformat(), video_id))
            conn.commit()

    def reset_daily_flag(self):
        """Reset the watched_today flag for all videos (called at 6 PM)"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE progress SET watched_today = 0')
            conn.commit()

    def set_video_as_today(self, video_id: str):
        """Set a video as watched today"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE progress
                SET watched_today = 1
                WHERE video_id = ?
            ''', (video_id,))
            conn.commit()

    def get_all_videos(self) -> list:
        """Get all videos in the playlist"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT v.id, v.video_id, v.title, v.duration, v.url,
                       p.current_timestamp, p.is_completed
                FROM videos v
                JOIN progress p ON v.video_id = p.video_id
                ORDER BY v.position_in_playlist ASC
            ''')

            videos = []
            for row in cursor.fetchall():
                videos.append({
                    'db_id': row[0],
                    'video_id': row[1],
                    'title': row[2],
                    'duration': row[3],
                    'url': row[4],
                    'current_timestamp': row[5],
                    'is_completed': bool(row[6])
                })
            return videos

    def clear_all_data(self):
        """Clear all data (useful for testing)"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM sessions')
            cursor.execute('DELETE FROM progress')
            cursor.execute('DELETE FROM videos')
            conn.commit()
