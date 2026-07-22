"""
Voice Assistant Plugin for code-Buddy.
Provides UI widgets for speech output test, microphone toggle, and TTS parameters.
"""
from typing import Dict, Any, Optional
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSlider, QFrame
from PySide6.QtCore import Qt
from plugins.plugin_base import PluginBase

class VoiceAssistantPlugin(PluginBase):
    def __init__(self):
        self.voice_mgr = None
        self.pet = None

    @property
    def name(self) -> str:
        return "Voice Assistant Plugin"

    @property
    def description(self) -> str:
        return "Controls Text-to-Speech (TTS) synthesis and voice command listening."

    def on_load(self, context: Dict[str, Any]):
        self.voice_mgr = context.get("voice")
        self.pet = context.get("pet")

    def on_unload(self):
        pass

    def get_widget(self) -> Optional[QWidget]:
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #1A1D2B;
                border: 1px solid rgba(124, 58, 237, 0.4);
                border-radius: 10px;
                padding: 12px;
            }
        """)
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        title = QLabel("🎙️ Voice & Audio Controls", panel)
        title.setStyleSheet("color: #A78BFA; font-weight: bold; font-size: 13px;")
        layout.addWidget(title)

        # Control Row
        btn_row = QHBoxLayout()
        test_speak_btn = QPushButton("🔊 Test Speech (TTS)", panel)
        test_speak_btn.clicked.connect(self._test_speech)
        btn_row.addWidget(test_speak_btn)

        self.mic_btn = QPushButton("🎤 Mic Listening: OFF", panel)
        self.mic_btn.setCheckable(True)
        self.mic_btn.clicked.connect(self._toggle_mic)
        btn_row.addWidget(self.mic_btn)

        layout.addLayout(btn_row)

        # Status Label
        self.status_label = QLabel("Status: Voice Ready", panel)
        self.status_label.setStyleSheet("color: #9CA3AF; font-size: 11px;")
        layout.addWidget(self.status_label)

        return panel

    def _test_speech(self):
        if self.voice_mgr:
            self.voice_mgr.speak("Hello! Voice synthesis is active on code-Buddy.")
        if self.pet:
            self.pet.say("Hello! Voice synthesis is active!")

    def _toggle_mic(self):
        if not self.voice_mgr:
            return

        if self.mic_btn.isChecked():
            self.voice_mgr.start_listening()
            self.mic_btn.setText("🎤 Mic Listening: ON")
            self.status_label.setText("Status: Listening for voice input...")
            if self.pet:
                self.pet.say("Listening for your voice!")
        else:
            self.voice_mgr.stop_listening()
            self.mic_btn.setText("🎤 Mic Listening: OFF")
            self.status_label.setText("Status: Voice Ready")
