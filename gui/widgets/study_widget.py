"""
ADHD Study Timer & XP Badge Widget for code-Buddy.
"""
from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QProgressBar, QStyle
from PySide6.QtCore import Qt, Slot

from database.db_manager import DatabaseManager
from ai.study.pomodoro import PomodoroTimer
from ai.study.study_manager import StudyManager

class StudyWidget(QFrame):
    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.study_mgr = StudyManager(db_manager)
        self.pomodoro = PomodoroTimer(db_manager, self)

        self.setObjectName("GlassPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Header with Level badge
        header = QHBoxLayout()
        title = QLabel("Focus Pomodoro", self)
        title.setStyleSheet("font-weight: bold; color: #34D399; font-size: 13px;")
        header.addWidget(title)

        self.level_badge = QLabel("Lvl 1", self)
        self.level_badge.setStyleSheet("""
            background-color: #7C3AED;
            color: #FFFFFF;
            font-weight: bold;
            font-size: 10px;
            padding: 2px 6px;
            border-radius: 4px;
        """)
        header.addWidget(self.level_badge)
        layout.addLayout(header)

        # Timer Display (e.g. 25:00)
        self.timer_label = QLabel("25:00", self)
        self.timer_label.setAlignment(Qt.AlignCenter)
        self.timer_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #F3F4F6;")
        layout.addWidget(self.timer_label)

        # Controls Row
        ctrl_layout = QHBoxLayout()
        self.start_btn = QPushButton("Start", self)
        self.start_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.start_btn.clicked.connect(self._toggle_timer)
        ctrl_layout.addWidget(self.start_btn)

        reset_btn = QPushButton("Reset", self)
        reset_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        reset_btn.clicked.connect(self.pomodoro.reset)
        ctrl_layout.addWidget(reset_btn)

        layout.addLayout(ctrl_layout)

        # XP Progress Bar
        self.xp_bar = QProgressBar(self)
        self.xp_bar.setFixedHeight(8)
        self.xp_bar.setTextVisible(False)
        self.xp_bar.setStyleSheet("""
            QProgressBar {
                background-color: #1A1D2B;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                background-color: #34D399;
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.xp_bar)

        self.pomodoro.tick.connect(self._on_tick)
        self.pomodoro.session_completed.connect(self._on_session_completed)

        self.update_xp_display()

    def _toggle_timer(self):
        if self.start_btn.text() == "Start":
            self.pomodoro.start()
            self.start_btn.setText("Pause")
            self.start_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPause))
        else:
            self.pomodoro.pause()
            self.start_btn.setText("Start")
            self.start_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))

    @Slot(int, int)
    def _on_tick(self, mins: int, secs: int):
        self.timer_label.setText(f"{mins:02d}:{secs:02d}")

    @Slot(str, int)
    def _on_session_completed(self, status: str, xp: int):
        self.start_btn.setText("Start")
        self.start_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.update_xp_display()

    def update_xp_display(self):
        level, current_xp, next_xp = self.study_mgr.calculate_level()
        self.level_badge.setText(f"Lvl {level}")
        self.xp_bar.setMaximum(next_xp)
        self.xp_bar.setValue(current_xp)
