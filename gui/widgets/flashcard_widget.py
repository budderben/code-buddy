"""
Leitner Flashcard Review & Deck Management Widget for code-Buddy.
Provides flashcard creation, Leitner box spaced repetition, deck filtering, answer flipping, and gamification XP integration.
"""
from typing import List, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QLineEdit, QTextEdit, QListWidget, QListWidgetItem,
    QMessageBox, QFrame, QSplitter, QStackedWidget, QStyle
)
from PySide6.QtCore import Qt, Signal

from database.db_manager import DatabaseManager
from database.models import Flashcard
from ai.study.study_manager import StudyManager

BOX_COLORS = {
    1: "#EF4444",  # Red (New / Needs Work)
    2: "#F97316",  # Orange
    3: "#FBBF24",  # Yellow
    4: "#3B82F6",  # Blue
    5: "#10B981"   # Green (Mastered)
}

class FlashcardWidget(QWidget):
    xp_gained = Signal(int)

    def __init__(self, db_manager: DatabaseManager, study_manager: Optional[StudyManager] = None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.study_mgr = study_manager or StudyManager(db_manager)
        self.cards: List[Flashcard] = []
        self.current_index = 0
        self.is_practice_mode = False

        self._init_ui()
        self.refresh_decks()
        self.refresh_cards()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)

        # Header Bar
        header = QHBoxLayout()
        title = QLabel("Spaced Repetition Flashcards")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #A78BFA;")
        header.addWidget(title)

        header.addWidget(QLabel("Deck:"))
        self.deck_combo = QComboBox()
        self.deck_combo.currentTextChanged.connect(self._on_deck_changed)
        header.addWidget(self.deck_combo)

        btn_refresh = QPushButton("Refresh")
        btn_refresh.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        btn_refresh.clicked.connect(self.refresh_cards)
        header.addWidget(btn_refresh)

        btn_reset = QPushButton("Practice All Cards")
        btn_reset.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        btn_reset.setToolTip("Reset review timer to practice all cards in deck immediately")
        btn_reset.clicked.connect(self._start_practice_mode)
        header.addWidget(btn_reset)

        self.btn_toggle_manage = QPushButton("Manage / Add Cards")
        self.btn_toggle_manage.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))
        self.btn_toggle_manage.clicked.connect(self._toggle_manage_view)
        header.addWidget(self.btn_toggle_manage)

        main_layout.addLayout(header)

        # Leitner Box Stats Bar
        self.stats_bar = QHBoxLayout()
        self.box_labels = {}
        for b in range(1, 6):
            lbl = QLabel(f"Box {b}: 0")
            lbl.setStyleSheet(f"""
                background-color: #1F2937;
                color: {BOX_COLORS[b]};
                font-weight: bold;
                font-size: 11px;
                padding: 4px 8px;
                border-radius: 6px;
                border: 1px solid {BOX_COLORS[b]};
            """)
            self.stats_bar.addWidget(lbl)
            self.box_labels[b] = lbl

        main_layout.addLayout(self.stats_bar)

        # Stacked Widget (Page 0 = Flashcard Reviewer, Page 1 = Manager)
        self.stack = QStackedWidget()

        # --- Page 0: Review View ---
        review_page = QWidget()
        review_layout = QVBoxLayout(review_page)
        review_layout.setContentsMargins(0, 0, 0, 0)
        review_layout.setSpacing(12)

        # Flashcard Frame
        self.card_frame = QFrame()
        self.card_frame.setStyleSheet("""
            QFrame {
                background-color: #1E1B4B;
                border: 2px solid #6366F1;
                border-radius: 12px;
                padding: 16px;
            }
        """)
        card_layout = QVBoxLayout(self.card_frame)

        # Card Header Meta (Deck Name & Box Level)
        meta_row = QHBoxLayout()
        self.card_deck_label = QLabel("Deck: General")
        self.card_deck_label.setStyleSheet("color: #9CA3AF; font-size: 12px; font-weight: bold;")
        meta_row.addWidget(self.card_deck_label)

        meta_row.addStretch()

        self.card_box_badge = QLabel("Box 1")
        self.card_box_badge.setStyleSheet("color: #FFFFFF; background-color: #EF4444; font-weight: bold; padding: 2px 8px; border-radius: 4px; font-size: 11px;")
        meta_row.addWidget(self.card_box_badge)

        card_layout.addLayout(meta_row)

        # Question Label
        self.question_label = QLabel("Question will appear here...")
        self.question_label.setWordWrap(True)
        self.question_label.setAlignment(Qt.AlignCenter)
        self.question_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #F3F4F6; min-height: 80px; margin: 12px 0px;")
        card_layout.addWidget(self.question_label)

        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("color: #374151;")
        card_layout.addWidget(divider)

        # Answer Label
        self.answer_label = QLabel("Click 'Show Answer' to flip card")
        self.answer_label.setWordWrap(True)
        self.answer_label.setAlignment(Qt.AlignCenter)
        self.answer_label.setStyleSheet("font-size: 15px; color: #34D399; font-style: italic; min-height: 60px; margin: 8px 0px;")
        card_layout.addWidget(self.answer_label)

        review_layout.addWidget(self.card_frame)

        # Controls Row
        ctrl_row = QHBoxLayout()
        self.btn_show_ans = QPushButton("Show Answer")
        self.btn_show_ans.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView))
        self.btn_show_ans.setStyleSheet("background-color: #4F46E5; color: white; font-weight: bold; padding: 8px 16px;")
        self.btn_show_ans.clicked.connect(self._show_answer)
        ctrl_row.addWidget(self.btn_show_ans)

        self.btn_remembered = QPushButton("Remembered (+15 XP)")
        self.btn_remembered.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        self.btn_remembered.setStyleSheet("background-color: #10B981; color: white; font-weight: bold; padding: 8px 16px;")
        self.btn_remembered.clicked.connect(lambda: self._answer(True))
        ctrl_row.addWidget(self.btn_remembered)

        self.btn_forgot = QPushButton("Forgot")
        self.btn_forgot.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogCancelButton))
        self.btn_forgot.setStyleSheet("background-color: #EF4444; color: white; font-weight: bold; padding: 8px 16px;")
        self.btn_forgot.clicked.connect(lambda: self._answer(False))
        ctrl_row.addWidget(self.btn_forgot)

        review_layout.addLayout(ctrl_row)

        # Progress / Status Label
        self.progress_label = QLabel("Card 0 of 0")
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.progress_label.setStyleSheet("color: #9CA3AF; font-size: 12px;")
        review_layout.addWidget(self.progress_label)

        self.stack.addWidget(review_page)

        # --- Page 1: Management View ---
        manage_page = QWidget()
        manage_layout = QVBoxLayout(manage_page)
        manage_layout.setContentsMargins(0, 0, 0, 0)
        manage_layout.setSpacing(10)

        # Creation Form Frame
        form_frame = QFrame()
        form_frame.setStyleSheet("background-color: #111827; border-radius: 8px; padding: 10px;")
        form_layout = QVBoxLayout(form_frame)

        form_title = QLabel("Create New Flashcard")
        form_title.setStyleSheet("font-weight: bold; color: #F3F4F6;")
        form_layout.addWidget(form_title)

        form_row = QHBoxLayout()
        form_row.addWidget(QLabel("Deck:"))
        self.input_deck = QLineEdit("General")
        self.input_deck.setPlaceholderText("Deck name...")
        form_row.addWidget(self.input_deck)
        form_layout.addLayout(form_row)

        self.input_q = QLineEdit()
        self.input_q.setPlaceholderText("Question or Front side...")
        form_layout.addWidget(self.input_q)

        self.input_a = QTextEdit()
        self.input_a.setPlaceholderText("Answer or Back side...")
        self.input_a.setMaximumHeight(70)
        form_layout.addWidget(self.input_a)

        btn_add_card = QPushButton("Save Flashcard")
        btn_add_card.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        btn_add_card.setStyleSheet("background-color: #10B981; color: white; font-weight: bold;")
        btn_add_card.clicked.connect(self._add_card)
        form_layout.addWidget(btn_add_card)

        manage_layout.addWidget(form_frame)

        # Cards List
        manage_layout.addWidget(QLabel("Existing Flashcards in Selected Deck:"))
        self.cards_list_widget = QListWidget()
        manage_layout.addWidget(self.cards_list_widget)

        btn_del_card = QPushButton("Delete Selected Flashcard")
        btn_del_card.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon))
        btn_del_card.setStyleSheet("background-color: #EF4444; color: white;")
        btn_del_card.clicked.connect(self._delete_selected_card)
        manage_layout.addWidget(btn_del_card)

        self.stack.addWidget(manage_page)

        main_layout.addWidget(self.stack)

    def refresh_decks(self):
        current = self.deck_combo.currentText()
        self.deck_combo.blockSignals(True)
        self.deck_combo.clear()
        self.deck_combo.addItem("All Decks")
        decks = self.db.get_flashcard_decks()
        for d in decks:
            if d and d != "All Decks":
                self.deck_combo.addItem(d)
        if current:
            idx = self.deck_combo.findText(current)
            if idx >= 0:
                self.deck_combo.setCurrentIndex(idx)
        self.deck_combo.blockSignals(False)

    def refresh_cards(self):
        deck = self.deck_combo.currentText()
        if self.is_practice_mode:
            self.cards = self.db.get_all_flashcards(deck if deck != "All Decks" else None)
        else:
            self.cards = self.db.get_due_flashcards(deck if deck != "All Decks" else None)

        self.current_index = 0
        self.update_stats()
        self.display_current_card()
        self.refresh_manage_list()

    def update_stats(self):
        stats = self.db.get_flashcard_stats()
        boxes = stats.get("boxes", {})
        for b in range(1, 6):
            count = boxes.get(f"box_{b}", 0)
            self.box_labels[b].setText(f"Box {b}: {count}")

    def display_current_card(self):
        if not self.cards:
            if self.is_practice_mode:
                self.question_label.setText("No flashcards found in database.\nUse 'Manage / Add Cards' to create some!")
            else:
                self.question_label.setText("All cards reviewed for now!\nClick 'Practice All Cards' to review without waiting.")
            self.answer_label.setText("")
            self.card_deck_label.setText("Deck: N/A")
            self.card_box_badge.setText("Box 0")
            self.card_box_badge.setStyleSheet("background-color: #6B7280; color: white;")
            self.progress_label.setText("0 / 0 Cards")
            self.btn_show_ans.setEnabled(False)
            self.btn_remembered.setEnabled(False)
            self.btn_forgot.setEnabled(False)
            return

        self.btn_show_ans.setEnabled(True)
        self.btn_remembered.setEnabled(True)
        self.btn_forgot.setEnabled(True)

        if self.current_index >= len(self.cards):
            self.current_index = 0

        import re
        card = self.cards[self.current_index]
        q_clean = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ue000-\uf8ff]", "", card.question or "").strip()
        q_clean = re.sub(r"\.{3,}\s*\d*", "", q_clean).strip()
        self.question_label.setText(q_clean or "Question unavailable")
        self.answer_label.setText("Click 'Show Answer' to reveal")
        self.answer_label.setStyleSheet("font-size: 15px; color: #6B7280; font-style: italic;")

        self.card_deck_label.setText(f"Deck: {card.deck}")
        box_num = min(5, max(1, card.box))
        color = BOX_COLORS.get(box_num, "#EF4444")
        self.card_box_badge.setText(f"Box {box_num}")
        self.card_box_badge.setStyleSheet(f"background-color: {color}; color: white; font-weight: bold; padding: 2px 8px; border-radius: 4px;")

        mode_text = " (Practice Mode)" if self.is_practice_mode else " (Due Review)"
        self.progress_label.setText(f"Card {self.current_index + 1} of {len(self.cards)}{mode_text}")

    def _show_answer(self):
        import re
        if self.cards and 0 <= self.current_index < len(self.cards):
            card = self.cards[self.current_index]
            a_clean = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ue000-\uf8ff]", "", card.answer or "").strip()
            a_clean = re.sub(r"\.{3,}\s*\d*", "", a_clean).strip()
            self.answer_label.setText(f"Answer: {a_clean}")
            self.answer_label.setStyleSheet("font-size: 16px; color: #34D399; font-weight: bold;")

    def _answer(self, remembered: bool):
        if not self.cards or self.current_index >= len(self.cards):
            return

        card = self.cards[self.current_index]
        self.study_mgr.review_card(card.id, remembered)
        if remembered:
            self.xp_gained.emit(15)

        self.cards.pop(self.current_index)
        self.update_stats()

        if self.cards:
            if self.current_index >= len(self.cards):
                self.current_index = 0
            self.display_current_card()
        else:
            self.refresh_cards()

    def _start_practice_mode(self):
        self.is_practice_mode = True
        deck = self.deck_combo.currentText()
        self.db.reset_deck_reviews(deck if deck != "All Decks" else None)
        self.refresh_cards()
        QMessageBox.information(self, "Practice Mode", f"All cards in '{deck}' are now ready for review!")

    def _on_deck_changed(self, text: str):
        self.refresh_cards()

    def _toggle_manage_view(self):
        if self.stack.currentIndex() == 0:
            self.stack.setCurrentIndex(1)
            self.btn_toggle_manage.setText("Back to Review")
            self.btn_toggle_manage.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowBack))
            self.refresh_manage_list()
        else:
            self.stack.setCurrentIndex(0)
            self.btn_toggle_manage.setText("Manage / Add Cards")
            self.btn_toggle_manage.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))
            self.refresh_cards()

    def _add_card(self):
        deck = self.input_deck.text().strip() or "General"
        q = self.input_q.text().strip()
        a = self.input_a.toPlainText().strip()

        if not q or not a:
            QMessageBox.warning(self, "Missing Content", "Please enter both a Question and an Answer.")
            return

        card = Flashcard(deck=deck, question=q, answer=a)
        self.db.add_flashcard(card)
        self.input_q.clear()
        self.input_a.clear()
        self.refresh_decks()
        self.refresh_manage_list()
        QMessageBox.information(self, "Card Created", f"Added flashcard to deck '{deck}'!")

    def refresh_manage_list(self):
        self.cards_list_widget.clear()
        deck = self.deck_combo.currentText()
        all_cards = self.db.get_all_flashcards(deck if deck != "All Decks" else None)
        for c in all_cards:
            item = QListWidgetItem(f"[{c.deck}] Q: {c.question} (Box {c.box})")
            item.setData(Qt.UserRole, c.id)
            self.cards_list_widget.addItem(item)

    def _delete_selected_card(self):
        item = self.cards_list_widget.currentItem()
        if not item:
            QMessageBox.warning(self, "No Selection", "Please select a flashcard to delete.")
            return

        card_id = item.data(Qt.UserRole)
        if card_id and self.db.delete_flashcard(card_id):
            self.refresh_manage_list()
            self.refresh_decks()
            self.update_stats()
            QMessageBox.information(self, "Card Deleted", "Flashcard deleted successfully.")
