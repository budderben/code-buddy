"""
Safe Shell Command Runner with Mandatory Visual UI Confirmation for code-Buddy.
"""
import subprocess
from datetime import datetime
from PySide6.QtWidgets import QMessageBox, QWidget
from database.db_manager import DatabaseManager
from database.models import CommandLog

class TerminalRunner:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def execute_with_confirmation(self, command: str, purpose: str = "", parent_widget: QWidget = None) -> bool:
        """Display a confirmation modal dialog before running any shell command."""
        msg_box = QMessageBox(parent_widget)
        msg_box.setWindowTitle("⚠️ Security Confirmation - code-Buddy")
        msg_box.setText("<b>code-Buddy requires authorization to run a system command.</b>")
        msg_box.setInformativeText(
            f"<b>Purpose:</b> {purpose or 'Automated Linux Command'}<br><br>"
            f"<b>Command:</b><br><code style='color: #F472B6;'>{command}</code><br><br>"
            f"Do you authorize this execution?"
        )
        msg_box.setIcon(QMessageBox.Warning)
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box.setDefaultButton(QMessageBox.No)

        reply = msg_box.exec()

        if reply == QMessageBox.Yes:
            try:
                res = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
                status = "executed" if res.returncode == 0 else "failed"
                self.db.log_command(CommandLog(command=command, purpose=purpose, status=status))
                return res.returncode == 0
            except Exception:
                self.db.log_command(CommandLog(command=command, purpose=purpose, status="error"))
                return False
        else:
            self.db.log_command(CommandLog(command=command, purpose=purpose, status="rejected"))
            return False
