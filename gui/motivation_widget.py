"""
Daily Motivational Messages Widget for code-Buddy Dashboard.
Provides encouragement quote generation, category filters, and companion notification triggers.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QFrame, QStyle
)
from PySide6.QtCore import Qt

from ai.motivation.motivation_manager import MotivationManager

class MotivationWidget(QWidget):
    def __init__(self, db_manager=None, pet_window=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.pet = pet_window
        self.manager = MotivationManager(db_manager)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        header = QHBoxLayout()
        header.addWidget(QLabel("Daily Motivation & Focus Mindset"))

        header.addWidget(QLabel("Category:"))
        self.cat_combo = QComboBox()
        self.cat_combo.addItems(["Coding", "Studying", "Productivity", "Health", "Creativity", "Focus", "Mindfulness"])
        header.addWidget(self.cat_combo)

        btn_gen = QPushButton("New Quote")
        btn_gen.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        btn_gen.clicked.connect(self._refresh_quote)
        header.addWidget(btn_gen)

        layout.addLayout(header)

        # Quote Card Display
        card = QFrame()
        card.setStyleSheet("background: rgba(124, 58, 237, 0.15); border: 1px solid #7C3AED; border-radius: 10px; padding: 16px;")
        card_layout = QVBoxLayout(card)

        self.greeting_label = QLabel("Good Day!")
        self.greeting_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #34D399;")
        card_layout.addWidget(self.greeting_label)

        self.quote_label = QLabel("Click 'New Quote' to generate your daily boost!")
        self.quote_label.setWordWrap(True)
        self.quote_label.setStyleSheet("font-size: 16px; font-style: italic; color: #F3F4F6; margin-top: 6px;")
        card_layout.addWidget(self.quote_label)

        btn_say = QPushButton("Tell Companion")
        btn_say.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation))
        btn_say.clicked.connect(self._say_to_pet)
        card_layout.addWidget(btn_say, alignment=Qt.AlignRight)

        layout.addWidget(card)
        self._refresh_quote()

    def _refresh_quote(self):
        cat = self.cat_combo.currentText()
        res = self.manager.get_daily_message(cat)
        self.greeting_label.setText(f"{res['greeting']} — Category: {res['category']}")
        self.quote_label.setText(f"\"{res['quote']}\"")

    def _say_to_pet(self):
        quote = self.quote_label.text()
        if self.pet:
            self.pet.say(quote)
