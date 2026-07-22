"""
Security Audit Log Plugin for code-Buddy.
Displays an audit log table of all shell commands executed, rejected, or failed by TerminalRunner.
"""
from typing import Dict, Any, Optional
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QFrame, QHeaderView
from PySide6.QtCore import Qt
from plugins.plugin_base import PluginBase
from database.db_manager import DatabaseManager

class SecurityAuditPlugin(PluginBase):
    def __init__(self):
        self.db: Optional[DatabaseManager] = None

    @property
    def name(self) -> str:
        return "Security Audit Log Plugin"

    @property
    def description(self) -> str:
        return "Inspects and audits all terminal command executions and authorization decisions."

    def on_load(self, context: Dict[str, Any]):
        self.db = context.get("db")

    def on_unload(self):
        pass

    def get_widget(self) -> Optional[QWidget]:
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #1A1D2B;
                border: 1px solid rgba(239, 68, 68, 0.4);
                border-radius: 10px;
                padding: 12px;
            }
        """)
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)

        header_layout = QVBoxLayout()
        title = QLabel("🛡️ Security & Command Audit Trail", panel)
        title.setStyleSheet("color: #F87171; font-weight: bold; font-size: 13px;")
        header_layout.addWidget(title)

        refresh_btn = QPushButton("🔄 Refresh Audit Logs", panel)
        refresh_btn.clicked.connect(self._refresh_logs)
        header_layout.addWidget(refresh_btn)
        layout.addLayout(header_layout)

        self.table = QTableWidget(panel)
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Command", "Status", "Timestamp"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #11131F;
                color: #F3F4F6;
                gridline-color: rgba(255, 255, 255, 0.1);
                border-radius: 6px;
                font-size: 11px;
            }
            QHeaderView::section {
                background-color: #1F2436;
                color: #A78BFA;
                padding: 4px;
                border: none;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table)

        self._refresh_logs()
        return panel

    def _refresh_logs(self):
        if not self.db:
            return

        logs = self.db.get_command_logs(limit=25)
        self.table.setRowCount(len(logs))

        for row, log in enumerate(logs):
            self.table.setItem(row, 0, QTableWidgetItem(str(log.id)))
            self.table.setItem(row, 1, QTableWidgetItem(log.command))
            
            status_item = QTableWidgetItem(log.status)
            if log.status == "executed":
                status_item.setForeground(Qt.green)
            elif log.status == "rejected":
                status_item.setForeground(Qt.yellow)
            else:
                status_item.setForeground(Qt.red)
            
            self.table.setItem(row, 2, status_item)
            self.table.setItem(row, 3, QTableWidgetItem(log.executed_at[:19] if log.executed_at else ""))
