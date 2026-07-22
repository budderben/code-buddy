"""
Screen Grab Tool for code-Buddy.
"""
import os
from datetime import datetime
from PySide6.QtGui import QGuiApplication

class ScreenshotTool:
    @staticmethod
    def capture_fullscreen(output_dir: str = "assets/captures") -> str:
        os.makedirs(output_dir, exist_ok=True)
        screen = QGuiApplication.primaryScreen()
        if not screen:
            return ""

        pixmap = screen.grabWindow(0)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(output_dir, f"screenshot_{timestamp}.png")
        pixmap.save(filename, "PNG")
        return filename
