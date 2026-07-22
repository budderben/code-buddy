"""
Example Plugin for code-Buddy: Git Status Monitor.
"""
import subprocess
from typing import Dict, Any, Optional
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QFrame
from plugins.plugin_base import PluginBase

class GitTrackerPlugin(PluginBase):
    @property
    def name(self) -> str:
        return "Git Repository Tracker"

    @property
    def description(self) -> str:
        return "Displays active Git branch and uncommitted changes count."

    def on_load(self, context: Dict[str, Any]):
        pass

    def on_unload(self):
        pass

    def get_widget(self) -> Optional[QWidget]:
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #1A1D2B;
                border: 1px solid rgba(124, 58, 237, 0.4);
                border-radius: 8px;
                padding: 8px;
            }
        """)
        layout = QVBoxLayout(panel)

        title = QLabel("🌿 Git Branch Tracker", panel)
        title.setStyleSheet("color: #A78BFA; font-weight: bold; font-size: 12px;")
        layout.addWidget(title)

        branch_info = self._get_git_branch()
        desc = QLabel(branch_info, panel)
        desc.setStyleSheet("color: #F3F4F6; font-size: 11px;")
        layout.addWidget(desc)

        return panel

    def _get_git_branch(self) -> str:
        try:
            res = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, timeout=2)
            if res.returncode == 0 and res.stdout.strip():
                return f"Active Branch: <b>{res.stdout.strip()}</b>"
        except Exception:
            pass
        return "Git Status: No git repo detected in working folder"
