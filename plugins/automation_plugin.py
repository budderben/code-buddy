"""
Linux System Automation Plugin for code-Buddy.
Provides GUI controls for master volume, screen brightness, screenshot capture, and lock screen.
"""
from typing import Dict, Any, Optional
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSlider, QFrame
from PySide6.QtCore import Qt
from plugins.plugin_base import PluginBase
from automation.system_control import SystemControl
from automation.screenshot import ScreenshotTool

class SystemAutomationPlugin(PluginBase):
    def __init__(self):
        self.pet = None

    @property
    def name(self) -> str:
        return "Linux System Automation Plugin"

    @property
    def description(self) -> str:
        return "Controls system audio volume, screen brightness, screenshots, and session locking."

    def on_load(self, context: Dict[str, Any]):
        self.pet = context.get("pet")

    def on_unload(self):
        pass

    def get_widget(self) -> Optional[QWidget]:
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #1A1D2B;
                border: 1px solid rgba(52, 211, 153, 0.4);
                border-radius: 10px;
                padding: 12px;
            }
        """)
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        env_name = SystemControl.get_desktop_env()
        title = QLabel(f"💻 System Automation ({env_name})", panel)
        title.setStyleSheet("color: #34D399; font-weight: bold; font-size: 13px;")
        layout.addWidget(title)

        # Volume Row
        vol_layout = QHBoxLayout()
        vol_label = QLabel("🔊 Volume:", panel)
        vol_label.setStyleSheet("color: #F3F4F6; font-size: 12px;")
        vol_layout.addWidget(vol_label)

        self.vol_slider = QSlider(Qt.Horizontal, panel)
        self.vol_slider.setRange(0, 100)
        self.vol_slider.setValue(SystemControl.get_volume())
        self.vol_slider.valueChanged.connect(self._on_vol_changed)
        vol_layout.addWidget(self.vol_slider)
        layout.addLayout(vol_layout)

        # Brightness Row
        bright_layout = QHBoxLayout()
        bright_label = QLabel("☀️ Brightness:", panel)
        bright_label.setStyleSheet("color: #F3F4F6; font-size: 12px;")
        bright_layout.addWidget(bright_label)

        self.bright_slider = QSlider(Qt.Horizontal, panel)
        self.bright_slider.setRange(10, 100)
        self.bright_slider.setValue(SystemControl.get_brightness())
        self.bright_slider.valueChanged.connect(self._on_bright_changed)
        bright_layout.addWidget(self.bright_slider)
        layout.addLayout(bright_layout)

        # Quick Actions Row
        action_row = QHBoxLayout()
        shot_btn = QPushButton("📸 Screenshot", panel)
        shot_btn.clicked.connect(self._take_screenshot)
        action_row.addWidget(shot_btn)

        lock_btn = QPushButton("🔒 Lock Session", panel)
        lock_btn.clicked.connect(SystemControl.lock_screen)
        action_row.addWidget(lock_btn)

        layout.addLayout(action_row)

        return panel

    def _on_vol_changed(self, value: int):
        SystemControl.set_volume(value)

    def _on_bright_changed(self, value: int):
        SystemControl.set_brightness(value)

    def _take_screenshot(self):
        filepath = ScreenshotTool.capture_fullscreen()
        if self.pet and filepath:
            self.pet.say(f"Screenshot saved to {filepath}", 3000)
