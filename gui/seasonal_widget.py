"""
Seasonal Animation Engine Widget for code-Buddy Dashboard.
Displays active season/holiday override options and ambient particle toggles.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QCheckBox, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from gui.desktop_pet.seasons import SeasonalEngine

class SeasonalWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.engine = SeasonalEngine()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("Seasonal Animation & Holiday Engine"))
        layout.addLayout(header)

        status_row = QHBoxLayout()
        status_row.addWidget(QLabel(f"Active Auto Season: {self.engine.active_season} | Holiday: {self.engine.active_holiday}"))
        layout.addLayout(status_row)

        override_row = QHBoxLayout()
        override_row.addWidget(QLabel("Manual Season Override:"))
        self.season_combo = QComboBox()
        self.season_combo.addItems(["Auto Detect", "Spring (Flowers)", "Summer (Sunshine)", "Autumn (Falling Leaves)", "Winter (Falling Snow)"])
        override_row.addWidget(self.season_combo)

        btn_apply = QPushButton("Apply Season")
        btn_apply.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        btn_apply.clicked.connect(self._apply)
        override_row.addWidget(btn_apply)

        layout.addLayout(override_row)

        self.cb_particles = QCheckBox("Enable Ambient Particles around Desktop Pet")
        self.cb_particles.setChecked(True)
        layout.addWidget(self.cb_particles)

    def _apply(self):
        sel = self.season_combo.currentText().split()[0]
        if sel != "Auto":
            self.engine.active_season = sel
            self.engine._init_particles()
        QMessageBox.information(self, "Season Applied", f"Updated active desktop season theme to {self.engine.active_season}!")
