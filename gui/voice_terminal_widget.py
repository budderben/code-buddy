"""
Voice-Controlled Terminal Widget for code-Buddy Dashboard.
Displays voice command recognition box, safety confirmation modal, dedicated terminal panel, and command history.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTextEdit, QListWidget, QListWidgetItem, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from voice.voice_terminal import VoiceTerminalEngine

class VoiceTerminalWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.engine = VoiceTerminalEngine(db_manager)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("Voice-Controlled Terminal & Shell Operator"))

        btn_mic = QPushButton("Speak Command")
        btn_mic.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaVolume))
        btn_mic.clicked.connect(self._simulate_voice_input)
        header.addWidget(btn_mic)

        layout.addLayout(header)

        # Voice command recognition box
        input_row = QHBoxLayout()
        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("Type or say command (e.g. 'run git status', 'open vs code', 'create folder')...")
        self.cmd_input.returnPressed.connect(self._process_command)
        input_row.addWidget(self.cmd_input)

        btn_exec = QPushButton("Execute")
        btn_exec.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        btn_exec.clicked.connect(self._process_command)
        input_row.addWidget(btn_exec)

        layout.addLayout(input_row)

        # Terminal Output Console
        layout.addWidget(QLabel("Dedicated Terminal Console Output:"))
        self.terminal_console = QTextEdit()
        self.terminal_console.setReadOnly(True)
        self.terminal_console.setStyleSheet("background-color: #0F172A; color: #38BDF8; font-family: monospace; font-size: 13px;")
        layout.addWidget(self.terminal_console)

        # Command History List
        layout.addWidget(QLabel("Execution History:"))
        self.history_list = QListWidget()
        layout.addWidget(self.history_list)

    def _simulate_voice_input(self):
        sample = "run git status"
        self.cmd_input.setText(sample)
        self._process_command()

    def _process_command(self):
        text = self.cmd_input.text().strip()
        if not text:
            return

        parsed = self.engine.parse_spoken_command(text)
        cmd_str = parsed["target_command"]

        if parsed["requires_confirmation"]:
            reply = QMessageBox.question(
                self, "⚠️ Security Confirmation Required",
                f"Destructive operation detected!\n\nCommand: `{cmd_str}`\n\nDo you authorize execution?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                self.terminal_console.append(f"[SECURITY] Rejected execution of destructive command: {cmd_str}\n")
                return

        res = self.engine.execute_command(cmd_str)
        output = f"$ {cmd_str}\n{res.get('output', '')}\n"
        self.terminal_console.append(output)

        item_text = f"[{'OK' if res.get('success') else 'ERR'}] {cmd_str}"
        self.history_list.insertItem(0, item_text)
        self.cmd_input.clear()
