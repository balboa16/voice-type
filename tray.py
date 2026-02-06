"""System tray icon for Voice Type."""

import os
import subprocess
import threading

import config
from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem


def _create_icon(color: str = "#4CAF50") -> Image.Image:
    """Create a simple microphone-style circle icon."""
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Outer circle
    draw.ellipse([4, 4, size - 4, size - 4], fill=color)
    # Inner mic shape (simple rectangle + circle)
    cx, cy = size // 2, size // 2
    # Mic body
    draw.rounded_rectangle(
        [cx - 8, cy - 16, cx + 8, cy + 4],
        radius=8,
        fill="white",
    )
    # Mic stand
    draw.arc([cx - 12, cy - 8, cx + 12, cy + 12], 0, 180, fill="white", width=3)
    draw.line([cx, cy + 12, cx, cy + 20], fill="white", width=3)
    draw.line([cx - 8, cy + 20, cx + 8, cy + 20], fill="white", width=3)
    return img


class TrayApp:
    """System tray application."""

    def __init__(self, on_quit: callable):
        self._on_quit = on_quit
        self._icon_idle = _create_icon("#4CAF50")  # green
        self._icon_recording = _create_icon("#F44336")  # red
        self._icon_processing = _create_icon("#FF9800")  # orange
        self._tray: Icon | None = None

    def _open_log(self, icon, item):
        if os.path.exists(config.LOG_FILE):
            subprocess.Popen(["notepad.exe", config.LOG_FILE])

    def _quit_action(self, icon, item):
        icon.stop()
        self._on_quit()

    def set_recording(self, recording: bool):
        """Update tray icon to reflect recording state."""
        if self._tray:
            self._tray.icon = self._icon_recording if recording else self._icon_idle

    def set_processing(self):
        """Update tray icon to show processing state."""
        if self._tray:
            self._tray.icon = self._icon_processing

    def set_idle(self):
        """Reset tray icon to idle state."""
        if self._tray:
            self._tray.icon = self._icon_idle

    def run(self):
        """Run the tray icon (blocks the calling thread)."""
        menu = Menu(
            MenuItem("Voice Type v1.0", lambda *_: None, enabled=False),
            Menu.SEPARATOR,
            MenuItem("Открыть лог", self._open_log),
            MenuItem("Выход", self._quit_action),
        )
        self._tray = Icon("voice-type", self._icon_idle, "Voice Type", menu)
        self._tray.run()

    def run_in_thread(self) -> threading.Thread:
        """Run tray in a background thread and return the thread."""
        t = threading.Thread(target=self.run, daemon=True)
        t.start()
        return t
