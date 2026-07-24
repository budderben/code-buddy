"""
Email Assistant Widget for code-Buddy Dashboard.
Displays unread emails, daily digest summaries, priority tags, meeting extraction, and suggested replies.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QListWidget, QListWidgetItem, QSplitter, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from productivity.email.email_assistant import EmailAssistant

class EmailWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.assistant = EmailAssistant(db_manager)
        self._init_ui()
        self._refresh_emails()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("Email Assistant & Daily Digest"))

        btn_digest = QPushButton("Daily Digest")
        btn_digest.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogInfoView))
        btn_digest.clicked.connect(self._show_digest)
        header.addWidget(btn_digest)

        btn_fetch = QPushButton("Sync Inbox")
        btn_fetch.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        btn_fetch.clicked.connect(self._refresh_emails)
        header.addWidget(btn_fetch)

        layout.addLayout(header)

        # Splitter: Left = Email List, Right = Details & Suggested Reply
        splitter = QSplitter(Qt.Horizontal)

        self.email_list = QListWidget()
        self.email_list.itemClicked.connect(self._on_email_selected)
        splitter.addWidget(self.email_list)

        self.detail_area = QTextEdit()
        self.detail_area.setPlaceholderText("Select an email to view summary, priority, and suggested reply...")
        splitter.addWidget(self.detail_area)

        splitter.setSizes([340, 460])
        layout.addWidget(splitter)

        self.current_emails = []

    def _refresh_emails(self):
        self.current_emails = self.assistant.fetch_unread_emails()
        self.email_list.clear()

        for e in self.current_emails:
            prio_badge = "[HIGH]" if e['priority'] == 'high' else ("[NORMAL]" if e['priority'] == 'normal' else "[LOW]")
            text = f"{prio_badge} {e['subject']}\nFrom: {e['sender']}"
            item = QListWidgetItem(text)
            self.email_list.addItem(item)

    def _on_email_selected(self, item: QListWidgetItem):
        idx = self.email_list.row(item)
        if 0 <= idx < len(self.current_emails):
            e = self.current_emails[idx]
            out = f"### {e['subject']}\n"
            out += f"**From**: {e['sender']}\n"
            out += f"**Priority**: {e['priority'].upper()}\n"
            if e['extracted_meeting']:
                out += f"**📅 Extracted Meeting/Deadline**: {e['extracted_meeting']}\n"
            out += f"\n**Summary**:\n{e['summary']}\n\n"
            if e['suggested_reply']:
                out += f"**💡 Suggested Quick Reply**:\n> {e['suggested_reply']}"
            self.detail_area.setText(out)

    def _show_digest(self):
        digest = self.assistant.generate_daily_digest()
        self.detail_area.setText(digest)
