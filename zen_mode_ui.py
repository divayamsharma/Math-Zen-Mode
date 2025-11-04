"""Zen Mode UI - Full screen video player with lockdown"""
import sys
import os
import json
import subprocess
from pathlib import Path
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton
)
from PyQt5.QtCore import Qt, QTimer, QSize, pyqtSignal, QObject
from PyQt5.QtGui import QFont, QColor
from config import MAX_ZEN_SESSION_DURATION, DB_PATH
from video_tracker import VideoTracker
from timer import ZenModeTimer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TimerSignals(QObject):
    """Signals for timer updates"""
    timeout = pyqtSignal()
    tick = pyqtSignal(int)


class ZenModeWindow(QMainWindow):
    """Full-screen zen mode window with video player and lockdown"""

    def __init__(self):
        super().__init__()
        self.tracker = VideoTracker()
        self.timer_signals = TimerSignals()
        self.zen_timer = None
        self.video_process = None
        self.current_video = None
        self.session_start_timestamp = None

        self._setup_ui()
        self._setup_signals()
        self._disable_system_keys()

    def _setup_ui(self):
        """Setup the UI"""
        self.setWindowTitle("Zen Mode")
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowFlags(
            Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        )

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Status label
        self.status_label = QLabel("Zen Mode Active")
        status_font = QFont()
        status_font.setPointSize(32)
        status_font.setBold(True)
        self.status_label.setFont(status_font)
        self.status_label.setStyleSheet("color: white; background-color: black;")
        self.status_label.setAlignment(Qt.AlignCenter)

        # Timer label
        self.timer_label = QLabel("00:00")
        timer_font = QFont()
        timer_font.setPointSize(48)
        timer_font.setBold(True)
        self.timer_label.setFont(timer_font)
        self.timer_label.setStyleSheet("color: #00FF00; background-color: black;")
        self.timer_label.setAlignment(Qt.AlignCenter)

        # Video info label
        self.video_label = QLabel()
        video_font = QFont()
        video_font.setPointSize(16)
        self.video_label.setFont(video_font)
        self.video_label.setStyleSheet("color: white; background-color: black;")
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setWordWrap(True)

        # Kill switch hint
        self.hint_label = QLabel("Kill switch: Cmd+Q | Ctrl+Alt+X | Esc")
        hint_font = QFont()
        hint_font.setPointSize(12)
        self.hint_label.setFont(hint_font)
        self.hint_label.setStyleSheet("color: #CCCCCC; background-color: black;")
        self.hint_label.setAlignment(Qt.AlignCenter)

        layout.addStretch()
        layout.addWidget(self.status_label)
        layout.addWidget(self.timer_label)
        layout.addWidget(self.video_label)
        layout.addStretch()
        layout.addWidget(self.hint_label)

        # Set full screen
        self.showFullScreen()

        # Center widget styling
        central_widget.setStyleSheet("background-color: black;")

    def _setup_signals(self):
        """Setup signal connections"""
        self.timer_signals.tick.connect(self._on_timer_tick)
        self.timer_signals.timeout.connect(self._on_timer_timeout)

    def _disable_system_keys(self):
        """Disable system keys (macOS specific)"""
        try:
            # Disable Mission Control, App Exposé, etc on macOS
            subprocess.run(
                ['defaults', 'write', 'com.apple.dock', 'mcx-expose-disabled', '-bool', 'TRUE'],
                capture_output=True
            )
            subprocess.run(['killall', 'Dock'], capture_output=True)
        except Exception as e:
            logger.warning(f"Could not disable system keys: {e}")

    def _enable_system_keys(self):
        """Re-enable system keys"""
        try:
            subprocess.run(
                ['defaults', 'write', 'com.apple.dock', 'mcx-expose-disabled', '-bool', 'FALSE'],
                capture_output=True
            )
            subprocess.run(['killall', 'Dock'], capture_output=True)
        except Exception as e:
            logger.warning(f"Could not enable system keys: {e}")

    def start_zen_session(self):
        """Start the zen mode session"""
        logger.info("Starting zen mode session")

        # Get current video
        self.current_video = self.tracker.get_current_video()

        if not self.current_video:
            logger.error("No video selected for zen mode")
            self.show_message("No video available")
            return

        # Update video label
        self.video_label.setText(f"Now watching: {self.current_video['title']}")

        # Calculate zen session duration (45 min or video length, whichever is shorter)
        video_duration = self.current_video['duration']
        start_timestamp = self.current_video['current_timestamp']
        remaining_video_duration = video_duration - start_timestamp

        zen_duration = min(MAX_ZEN_SESSION_DURATION, remaining_video_duration)

        if zen_duration <= 0:
            logger.warning("Video has no remaining duration")
            self.show_message("Video already completed")
            return

        logger.info(f"Zen session duration: {zen_duration} seconds")

        # Start the timer
        self.zen_timer = ZenModeTimer(int(zen_duration))
        self.zen_timer.on_timeout_callback = self._on_zen_session_end
        self.zen_timer.start()

        # Start video playback
        self._start_video_playback()

        # Update timer display periodically
        self.timer_update = QTimer()
        self.timer_update.timeout.connect(self._update_timer_display)
        self.timer_update.start(1000)  # Update every second

    def _start_video_playback(self):
        """Start playing the video"""
        try:
            video_url = self.current_video['url']
            start_time = self.current_video['current_timestamp']

            logger.info(f"Starting video playback: {video_url}")

            # Use mpv for video playback (full screen)
            # mpv is a popular video player available on macOS
            cmd = [
                'mpv',
                '--fullscreen',
                '--keep-open=yes',
                '--no-audio-display',
                '--osc=no',  # Hide controls
                '--title=Zen Mode',
                f'--start={start_time}',
                video_url
            ]

            self.video_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )

            logger.info("Video playback started")

        except FileNotFoundError:
            logger.error("mpv not found. Please install it with: brew install mpv")
            self.show_message("Video player not found. Install mpv with: brew install mpv")
        except Exception as e:
            logger.error(f"Error starting video: {e}")
            self.show_message(f"Error starting video: {e}")

    def _update_timer_display(self):
        """Update the timer display"""
        if self.zen_timer and self.zen_timer.is_running:
            remaining = self.zen_timer.get_remaining_time()
            self.timer_label.setText(self.zen_timer.get_time_display())

            # Calculate timestamp progress
            if self.current_video and self.video_process:
                elapsed = int(self.zen_timer.duration_seconds - remaining)
                new_timestamp = self.current_video['current_timestamp'] + elapsed
                self.tracker.update_video_progress(
                    self.current_video['video_id'],
                    new_timestamp,
                    elapsed / 60.0  # Convert to minutes
                )

    def _on_zen_session_end(self):
        """Called when zen mode session ends"""
        logger.info("Zen mode session ended")
        self.timer_update.stop()

        # Stop video playback
        self._stop_video_playback()

        # Update final timestamp
        if self.current_video and self.zen_timer:
            final_timestamp = (
                self.current_video['current_timestamp'] +
                (self.zen_timer.duration_seconds - self.zen_timer.get_remaining_time())
            )
            self.tracker.update_video_progress(
                self.current_video['video_id'],
                int(final_timestamp)
            )

        self.show_message("Zen mode session completed!")
        QTimer.singleShot(3000, self.exit_zen_mode)

    def _stop_video_playback(self):
        """Stop the video playback"""
        if self.video_process:
            try:
                self.video_process.terminate()
                self.video_process.wait(timeout=5)
            except Exception as e:
                logger.error(f"Error stopping video: {e}")
                try:
                    self.video_process.kill()
                except:
                    pass

    def _on_timer_tick(self, remaining):
        """Called on each timer tick"""
        self.timer_label.setText(f"{remaining // 60:02d}:{remaining % 60:02d}")

    def _on_timer_timeout(self):
        """Called when timer times out"""
        self._on_zen_session_end()

    def show_message(self, message: str):
        """Show a message on screen"""
        self.status_label.setText(message)

    def keyPressEvent(self, event):
        """Handle key press events - Multiple kill switch options for Mac"""
        modifiers = event.modifiers()
        key = event.key()

        # Kill switch options:
        # 1. Cmd+Q (Mac standard quit) - Most intuitive for Mac users
        # 2. Ctrl+Alt+X / Ctrl+Option+X (universal)
        # 3. Escape (emergency escape)

        is_cmd_q = (modifiers == Qt.MetaModifier and key == Qt.Key_Q)
        is_ctrl_alt_x = (modifiers == (Qt.ControlModifier | Qt.AltModifier) and key == Qt.Key_X)
        is_escape = (key == Qt.Key_Escape)

        if is_cmd_q or is_ctrl_alt_x or is_escape:
            logger.info(f"Kill switch activated via: {self._get_key_name(key, modifiers)}")
            self.exit_zen_mode()
        else:
            super().keyPressEvent(event)

    def _get_key_name(self, key: int, modifiers: int) -> str:
        """Get human-readable key name for logging"""
        key_names = {
            Qt.Key_Q: "Cmd+Q",
            Qt.Key_X: "Ctrl+Alt+X",
            Qt.Key_Escape: "Escape"
        }
        return key_names.get(key, "Unknown")

    def exit_zen_mode(self):
        """Exit zen mode"""
        logger.info("Exiting zen mode")

        # Stop everything
        if self.zen_timer:
            self.zen_timer.stop()

        if hasattr(self, 'timer_update'):
            self.timer_update.stop()

        self._stop_video_playback()
        self._enable_system_keys()

        self.close()
        QApplication.quit()


def launch_zen_mode():
    """Launch the zen mode application"""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    window = ZenModeWindow()
    window.start_zen_session()

    sys.exit(app.exec_())


if __name__ == "__main__":
    launch_zen_mode()
