"""
Linux System Automation Control module for code-Buddy.
Provides safe system hooks for volume, brightness, power state, app launching, and clipboard.
"""
import os
import subprocess
from typing import Optional
from PySide6.QtGui import QGuiApplication

class SystemControl:
    @staticmethod
    def launch_app(app_name: str) -> bool:
        try:
            subprocess.Popen([app_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception:
            return False

    @staticmethod
    def set_volume(level_pct: int):
        """Set master audio volume percentage."""
        level_pct = max(0, min(100, level_pct))
        try:
            subprocess.run(["amixer", "-q", "set", "Master", f"{level_pct}%"], check=False)
        except Exception:
            try:
                subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{level_pct}%"], check=False)
            except Exception:
                pass

    @staticmethod
    def set_brightness(level_pct: int):
        """Set display brightness percentage."""
        level_pct = max(1, min(100, level_pct))
        try:
            subprocess.run(["brightnessctl", "set", f"{level_pct}%"], check=False)
        except Exception:
            pass

    @staticmethod
    def lock_screen():
        try:
            subprocess.run(["loginctl", "lock-session"], check=False)
        except Exception:
            pass

    @staticmethod
    def suspend():
        try:
            subprocess.run(["systemctl", "suspend"], check=False)
        except Exception:
            pass

    @staticmethod
    def set_clipboard(text: str):
        clipboard = QGuiApplication.clipboard()
        if clipboard:
            clipboard.setText(text)

    @staticmethod
    def get_clipboard() -> str:
        clipboard = QGuiApplication.clipboard()
        return clipboard.text() if clipboard else ""
