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

class DashboardOverlay(QMainWindow):
    def __init__(self, db_manager: DatabaseManager, plugin_mgr=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.plugin_mgr = plugin_mgr
        self.study_mgr = StudyManager(db_manager)

        self.setWindowTitle("code-Buddy Dashboard")
        self.resize(900, 640)
        self.setStyleSheet(DARK_THEME_QSS)

        self._init_ui()
        self.refresh_tasks()
        self.refresh_flashcards()

    def _init_ui(self):
        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # Left Column (System Monitor & Study Pomodoro)
        left_col = QVBoxLayout()
        left_col.setSpacing(16)

        self.sys_widget = SystemMonitorWidget(self)
        left_col.addWidget(self.sys_widget)

        self.study_widget = StudyWidget(self.db, self)
        left_col.addWidget(self.study_widget)

        left_col.addStretch()
        main_layout.addLayout(left_col, stretch=1)

        # Right Column (Tabbed Dashboard: Tasks, Flashcards, Plugins)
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

        add_task_btn = QPushButton("➕ Add", tasks_tab)
        add_task_btn.clicked.connect(self._add_task)
        task_input_row.addWidget(add_task_btn)

        tasks_layout.addLayout(task_input_row)

        self.task_list = QListWidget(tasks_tab)
        tasks_layout.addWidget(self.task_list)

        tabs.addTab(tasks_tab, "📋 Tasks & Daily Goals")

        # --- Flashcards Tab ---
        cards_tab = QWidget()
        cards_layout = QVBoxLayout(cards_tab)
        cards_layout.setContentsMargins(12, 12, 12, 12)

        self.card_q_label = QLabel("Click 'Next Card' to start study session", cards_tab)
        self.card_q_label.setWordWrap(True)
        self.card_q_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #A78BFA; margin-bottom: 8px;")
        cards_layout.addWidget(self.card_q_label)

        self.card_a_label = QLabel("", cards_tab)
        self.card_a_label.setWordWrap(True)
        self.card_a_label.setStyleSheet("font-size: 14px; color: #34D399; margin-bottom: 16px;")
        cards_layout.addWidget(self.card_a_label)

        card_btn_row = QHBoxLayout()
        self.show_ans_btn = QPushButton("👁️ Show Answer", cards_tab)
        self.show_ans_btn.clicked.connect(self._show_card_answer)
        card_btn_row.addWidget(self.show_ans_btn)

        self.easy_btn = QPushButton("✅ Remembered (+15 XP)", cards_tab)
        self.easy_btn.clicked.connect(lambda: self._answer_card(True))
        card_btn_row.addWidget(self.easy_btn)

        self.hard_btn = QPushButton("❌ Forgot", cards_tab)
        self.hard_btn.clicked.connect(lambda: self._answer_card(False))
        card_btn_row.addWidget(self.hard_btn)

        cards_layout.addLayout(card_btn_row)
        cards_layout.addStretch()

        tabs.addTab(cards_tab, "🎴 Spaced Flashcards")

        # --- Plugins & Extensions Tab ---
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

        tabs.addTab(plugins_tab, "🔌 Plugins & Extensions")

        main_layout.addWidget(tabs, stretch=2)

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
        self.current_due_cards = self.db.get_due_flashcards()
        if self.current_due_cards:
            self.current_card_index = 0
            self._display_current_card()
        else:
            self.card_q_label.setText("🎉 All reviewed! No due flashcards right now.")
            self.card_a_label.setText("")

    def _display_current_card(self):
        if 0 <= self.current_card_index < len(self.current_due_cards):
            card = self.current_due_cards[self.current_card_index]
            self.card_q_label.setText(f"Question: {card.question}")
            self.card_a_label.setText("")

    def _show_card_answer(self):
        if 0 <= self.current_card_index < len(self.current_due_cards):
            card = self.current_due_cards[self.current_card_index]
            self.card_a_label.setText(f"Answer: {card.answer}")

    def _answer_card(self, remembered: bool):
        if 0 <= self.current_card_index < len(self.current_due_cards):
            card = self.current_due_cards[self.current_card_index]
            self.study_mgr.review_card(card.id, remembered)
            self.current_card_index += 1
            if self.current_card_index < len(self.current_due_cards):
                self._display_current_card()
            else:
                self.refresh_flashcards()
            self.study_widget.update_xp_display()
