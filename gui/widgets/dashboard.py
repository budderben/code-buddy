"""
Dashboard Overlay Window for code-Buddy.
Integrates System Monitor, ADHD Study Timer, Tasks Checklist, Flashcards, and Widget cards.
"""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QLineEdit, QCheckBox, QTabWidget, QFrame,
    QScrollArea
)
from PySide6.QtCore import Qt

from database.db_manager import DatabaseManager
from database.models import Task, Flashcard
from .system_widget import SystemMonitorWidget
from .study_widget import StudyWidget
from ai.study.study_manager import StudyManager
from gui.common import DARK_THEME_QSS
from gui.ocr_widget import OCRWidget
from gui.pdf_widget import PDFWidget
from gui.doc_search_widget import DocumentSearchWidget
from gui.image_caption_widget import ImageCaptionWidget
from gui.motivation_widget import MotivationWidget
from gui.calendar_widget import CalendarWidget
from gui.email_widget import EmailWidget
from gui.docker_widget import DockerWidget
from gui.github_widget import GitHubWidget
from gui.code_indexing_widget import CodeIndexingWidget
from gui.voice_terminal_widget import VoiceTerminalWidget
from gui.wallpaper_widget import WallpaperWidget
from gui.character_customizer_widget import CharacterCustomizerWidget
from gui.seasonal_widget import SeasonalWidget
from gui.achievement_widget import AchievementWidget
from gui.marketplace_widget import MarketplaceWidget

class DashboardOverlay(QMainWindow):
    def __init__(self, db_manager: DatabaseManager, pet_window=None, plugin_mgr=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.pet = pet_window
        self.plugin_mgr = plugin_mgr
        self.study_mgr = StudyManager(db_manager)

        self.setWindowTitle("code-Buddy Advanced Productivity & AI Dashboard")
        self.resize(1080, 720)
        self.setStyleSheet(DARK_THEME_QSS)

        self._init_ui()
        self.refresh_tasks()
        self.refresh_flashcards()

    def _init_ui(self):
        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        # Left Column (System Monitor & Study Pomodoro)
        left_col = QVBoxLayout()
        left_col.setSpacing(12)

        self.sys_widget = SystemMonitorWidget(self)
        left_col.addWidget(self.sys_widget)

        self.study_widget = StudyWidget(self.db, self)
        left_col.addWidget(self.study_widget)

        left_col.addStretch()
        main_layout.addLayout(left_col, stretch=1)

        # Right Column (Multi-Tabbed Dashboard)
        tabs = QTabWidget(self)
        
        # --- Tasks Tab ---
        tasks_tab = QWidget()
        tasks_layout = QVBoxLayout(tasks_tab)
        tasks_layout.setContentsMargins(12, 12, 12, 12)

        task_input_row = QHBoxLayout()
        self.task_entry = QLineEdit(tasks_tab)
        self.task_entry.setPlaceholderText("Add a new task or goal...")
        self.task_entry.returnPressed.connect(self._add_task)
        task_input_row.addWidget(self.task_entry)

        from PySide6.QtWidgets import QStyle
        add_task_btn = QPushButton("Add Task", tasks_tab)
        add_task_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogNewFolder))
        add_task_btn.clicked.connect(self._add_task)
        task_input_row.addWidget(add_task_btn)

        tasks_layout.addLayout(task_input_row)

        self.task_list = QListWidget(tasks_tab)
        tasks_layout.addWidget(self.task_list)

        idx_tasks = tabs.addTab(tasks_tab, "Tasks & Goals")
        tabs.setTabIcon(idx_tasks, self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))

        # --- Flashcards Tab ---
        from .flashcard_widget import FlashcardWidget
        self.flashcard_widget = FlashcardWidget(self.db, self.study_mgr, self)
        self.flashcard_widget.xp_gained.connect(lambda xp: self.study_widget.update_xp_display())
        idx_cards = tabs.addTab(self.flashcard_widget, "Flashcards")
        tabs.setTabIcon(idx_cards, self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))

        # --- AI Modules Tabs ---
        idx_search = tabs.addTab(DocumentSearchWidget(self.db, self), "Search")
        tabs.setTabIcon(idx_search, self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogListView))

        idx_pdf = tabs.addTab(PDFWidget(self.db, self), "PDF Summary")
        tabs.setTabIcon(idx_pdf, self.style().standardIcon(QStyle.StandardPixmap.SP_FileIcon))

        idx_ocr = tabs.addTab(OCRWidget(self.db, self), "OCR")
        tabs.setTabIcon(idx_ocr, self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView))

        idx_vision = tabs.addTab(ImageCaptionWidget(self.db, self), "Vision")
        tabs.setTabIcon(idx_vision, self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogInfoView))

        # --- Productivity & Dev Tools Tabs ---
        idx_cal = tabs.addTab(CalendarWidget(self.db, self.pet, self), "Calendar")
        tabs.setTabIcon(idx_cal, self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogStart))

        idx_email = tabs.addTab(EmailWidget(self.db, self), "Email")
        tabs.setTabIcon(idx_email, self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation))

        idx_docker = tabs.addTab(DockerWidget(self.db, self), "Docker")
        tabs.setTabIcon(idx_docker, self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))

        idx_gh = tabs.addTab(GitHubWidget(self.db, self), "GitHub")
        tabs.setTabIcon(idx_gh, self.style().standardIcon(QStyle.StandardPixmap.SP_DriveNetIcon))

        idx_code = tabs.addTab(CodeIndexingWidget(self.db, self), "Code Index")
        tabs.setTabIcon(idx_code, self.style().standardIcon(QStyle.StandardPixmap.SP_FileIcon))

        idx_voice = tabs.addTab(VoiceTerminalWidget(self.db, self), "Voice Terminal")
        tabs.setTabIcon(idx_voice, self.style().standardIcon(QStyle.StandardPixmap.SP_MediaVolume))

        # --- Personalization & Gamification Tabs ---
        idx_wall = tabs.addTab(WallpaperWidget(self.db, self), "Wallpapers")
        tabs.setTabIcon(idx_wall, self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))

        idx_mot = tabs.addTab(MotivationWidget(self.db, self.pet, self), "Motivation")
        tabs.setTabIcon(idx_mot, self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation))

        idx_comp = tabs.addTab(CharacterCustomizerWidget(self.db, self.pet, self), "Companions")
        tabs.setTabIcon(idx_comp, self.style().standardIcon(QStyle.StandardPixmap.SP_TitleBarMenuButton))

        idx_seas = tabs.addTab(SeasonalWidget(self), "Seasons")
        tabs.setTabIcon(idx_seas, self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogStart))

        idx_ach = tabs.addTab(AchievementWidget(self.db, self.pet, self), "Achievements")
        tabs.setTabIcon(idx_ach, self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))

        idx_mkt = tabs.addTab(MarketplaceWidget(self.db, self), "Marketplace")
        tabs.setTabIcon(idx_mkt, self.style().standardIcon(QStyle.StandardPixmap.SP_DriveHDIcon))

        # --- Plugins Tab ---
        plugins_tab = QWidget()
        plugins_layout = QVBoxLayout(plugins_tab)
        plugins_layout.setContentsMargins(12, 12, 12, 12)

        scroll = QScrollArea(plugins_tab)
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(12)

        if self.plugin_mgr and self.plugin_mgr.plugins:
            for p_name, plugin in self.plugin_mgr.plugins.items():
                widget = plugin.get_widget()
                if widget:
                    scroll_layout.addWidget(widget)
        else:
            no_plugins = QLabel("No active plugins found in plugins/", plugins_tab)
            no_plugins.setStyleSheet("color: #9CA3AF; font-style: italic;")
            scroll_layout.addWidget(no_plugins)

        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        plugins_layout.addWidget(scroll)

        idx_plug = tabs.addTab(plugins_tab, "Plugins")
        tabs.setTabIcon(idx_plug, self.style().standardIcon(QStyle.StandardPixmap.SP_CommandLink))

        main_layout.addWidget(tabs, stretch=3)

        self.current_due_cards = []
        self.current_card_index = 0



    def refresh_tasks(self):
        self.task_list.clear()
        tasks = self.db.get_tasks()
        for t in tasks:
            item = QListWidgetItem()
            cb = QCheckBox(t.title)
            cb.setChecked(t.completed)
            cb.stateChanged.connect(lambda state, tid=t.id: self.db.toggle_task(tid, state == 2))
            cb.setStyleSheet("QCheckBox { font-size: 13px; color: #F3F4F6; }")
            self.task_list.addItem(item)
            self.task_list.setItemWidget(item, cb)

    def _add_task(self):
        text = self.task_entry.text().strip()
        if text:
            task = Task(title=text)
            self.db.add_task(task)
            self.task_entry.clear()
            self.refresh_tasks()

    def refresh_flashcards(self):
        if hasattr(self, "flashcard_widget"):
            self.flashcard_widget.refresh_cards()
