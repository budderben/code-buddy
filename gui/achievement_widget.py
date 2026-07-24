"""
Achievement & Badge Widget for code-Buddy Dashboard.
Displays profile level banner, grid of unlocked and locked badges with progress bars, and shareable achievement card generator.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QProgressBar,
    QListWidget, QListWidgetItem, QFrame, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from gamification.achievement_manager import AchievementManager

class AchievementWidget(QWidget):
    def __init__(self, db_manager=None, pet_window=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.pet = pet_window
        self.manager = AchievementManager(db_manager, pet_window)
        self._init_ui()
        self.refresh_display()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Profile level banner
        banner = QFrame()
        banner.setStyleSheet("background: linear-gradient(135deg, #7C3AED, #3B82F6); border-radius: 10px; padding: 14px;")
        banner_layout = QVBoxLayout(banner)

        self.level_label = QLabel("Level 1 Productivity Champion", banner)
        self.level_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #FFFFFF;")
        banner_layout.addWidget(self.level_label)

        self.xp_bar = QProgressBar(banner)
        self.xp_bar.setRange(0, 100)
        self.xp_bar.setValue(0)
        self.xp_bar.setStyleSheet("QProgressBar { background: rgba(255,255,255,0.2); border-radius: 6px; height: 16px; text-align: center; color: #FFF; } QProgressBar::chunk { background: #34D399; border-radius: 6px; }")
        banner_layout.addWidget(self.xp_bar)

        layout.addWidget(banner)

        header = QHBoxLayout()
        header.addWidget(QLabel("Badges & Achievements"))

        btn_test_unlock = QPushButton("Test Unlock")
        btn_test_unlock.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        btn_test_unlock.clicked.connect(self._test_unlock)
        header.addWidget(btn_test_unlock)

        layout.addLayout(header)

        self.badge_list = QListWidget()
        layout.addWidget(self.badge_list)

    def refresh_display(self):
        lvl_data = self.manager.calculate_level()
        self.level_label.setText(f"Level {lvl_data['level']} Productivity Champion ({lvl_data['total_xp']} Total XP)")
        self.xp_bar.setValue(lvl_data['xp_in_level'])

        achievements = self.manager.get_achievements()
        self.badge_list.clear()

        for a in achievements:
            status = f"✅ UNLOCKED (+{a.xp_reward} XP)" if a.unlocked else f"🔒 Locked ({a.progress}/{a.max_progress})"
            text = f"{a.icon} {a.title} — {status}\n   {a.description}"
            item = QListWidgetItem(text)
            self.badge_list.addItem(item)

    def _test_unlock(self):
        unlocked = self.manager.trigger_progress("first_chat", 1)
        self.refresh_display()
        if unlocked:
            QMessageBox.information(self, "Achievement Unlocked", f"Unlocked {unlocked.title}! Awarded +{unlocked.xp_reward} XP!")
