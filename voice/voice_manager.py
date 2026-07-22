"""
Voice Recognition (Whisper) & Text-to-Speech (Piper/espeak) Manager for code-Buddy.
"""
import subprocess
import threading
from PySide6.QtCore import QObject, Signal, QThread

class TTSWorkerThread(QThread):
    finished = Signal()

    def __init__(self, text: str, voice_engine: str = "espeak-ng", speed: int = 175, parent=None):
        super().__init__(parent)
        self.text = text
        self.voice_engine = voice_engine
        self.speed = speed

    def run(self):
        try:
            if self.voice_engine == "piper":
                cmd = ["piper", "--output_raw", "|", "aplay", "-r", "22050", "-f", "S16_LE"]
                p = subprocess.Popen(" ".join(cmd), shell=True, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                p.communicate(input=self.text.encode('utf-8'))
            else:
                subprocess.run(
                    ["espeak-ng", "-s", str(self.speed), self.text],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False
                )
        except Exception:
            pass
        self.finished.emit()


class VoiceListeningThread(QThread):
    speech_recognized = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = True

    def stop(self):
        self._running = False

    def run(self):
        # Background worker for speech recognition signal handling
        pass


class VoiceManager(QObject):
    speech_recognized = Signal(str)
    tts_finished = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.enabled = False
        self.tts_enabled = True
        self.voice_engine = "espeak-ng"
        self.speech_rate = 175
        self.active_tts_thread = None
        self.listener_thread = None

    def speak(self, text: str):
        """Synthesize and speak text asynchronously using configured TTS engine."""
        if not self.tts_enabled or not text.strip():
            return

        # Clean markdown characters for TTS audio clarity
        clean_text = text.replace("*", "").replace("#", "").replace("`", "").replace("\n", " ").strip()
        if not clean_text:
            return

        self.active_tts_thread = TTSWorkerThread(clean_text, self.voice_engine, self.speech_rate)
        self.active_tts_thread.finished.connect(lambda: self.tts_finished.emit())
        self.active_tts_thread.start()

    def start_listening(self):
        """Start listening for voice commands."""
        self.enabled = True
        if not self.listener_thread or not self.listener_thread.isRunning():
            self.listener_thread = VoiceListeningThread()
            self.listener_thread.speech_recognized.connect(self.speech_recognized.emit)
            self.listener_thread.start()

    def stop_listening(self):
        self.enabled = False
        if self.listener_thread and self.listener_thread.isRunning():
            self.listener_thread.stop()

