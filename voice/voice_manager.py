"""
Voice Recognition (Whisper) & Text-to-Speech (Piper) Manager for code-Buddy.
"""
import subprocess
from PySide6.QtCore import QObject, Signal

class VoiceManager(QObject):
    speech_recognized = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.enabled = False

    def speak(self, text: str):
        """Synthesize and speak text using Piper or espeak fallback."""
        try:
            # Try espeak or piper
            subprocess.Popen(["espeak-ng", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass

    def start_listening(self):
        """Start listening for voice commands."""
        self.enabled = True

    def stop_listening(self):
        self.enabled = False
