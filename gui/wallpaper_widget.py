"""
AI Wallpaper Generator Widget for code-Buddy Dashboard.
Supports generating wallpapers from text prompts, preset categories, wallpaper gallery grid, and setting system wallpaper.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QListWidget, QListWidgetItem, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from gui.wallpapers.wallpaper_generator import WallpaperGenerator

class WallpaperWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.generator = WallpaperGenerator(db_manager)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("AI & Procedural Wallpaper Generator"))
        layout.addLayout(header)

        # Generation Bar
        gen_row = QHBoxLayout()
        self.prompt_input = QLineEdit()
        self.prompt_input.setPlaceholderText("Enter prompt (e.g. 'Cyberpunk neon city with glowing code lines')...")
        gen_row.addWidget(self.prompt_input)

        gen_row.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Coding", "Minimalist", "Nature", "Cyberpunk", "Anime", "Abstract", "Seasonal", "Productivity"])
        gen_row.addWidget(self.theme_combo)

        btn_gen = QPushButton("Generate")
        btn_gen.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))
        btn_gen.clicked.connect(self._generate)
        gen_row.addWidget(btn_gen)

        layout.addLayout(gen_row)

        # Preview area & Action bar
        self.preview_label = QLabel("Generated Wallpaper Preview Will Appear Here", self)
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("border: 2px solid #7C3AED; border-radius: 8px; color: #A78BFA; min-height: 240px; background: #0F172A;")
        layout.addWidget(self.preview_label)

        action_row = QHBoxLayout()
        btn_set_bg = QPushButton("Set as System Wallpaper")
        btn_set_bg.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))
        btn_set_bg.clicked.connect(self._set_wallpaper)
        action_row.addWidget(btn_set_bg)

        layout.addLayout(action_row)
        self.last_generated_path = None

    def _generate(self):
        prompt = self.prompt_input.text().strip() or "Local AI Coding Theme"
        theme = self.theme_combo.currentText()
        res = self.generator.generate_wallpaper(prompt, category=theme)

        if res.get("success"):
            self.last_generated_path = res["path"]
            pix = QPixmap(res["path"])
            scaled = pix.scaled(640, 360, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.preview_label.setPixmap(scaled)
            QMessageBox.information(self, "Wallpaper Generated", f"Created wallpaper for theme '{theme}'!")

    def _set_wallpaper(self):
        if not self.last_generated_path:
            QMessageBox.warning(self, "No Wallpaper", "Generate a wallpaper first!")
            return

        if self.generator.set_system_wallpaper(self.last_generated_path):
            QMessageBox.information(self, "System Wallpaper", "Successfully updated system desktop wallpaper!")
        else:
            QMessageBox.warning(self, "Wallpaper Error", "Failed to set system wallpaper.")
