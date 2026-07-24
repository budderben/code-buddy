"""
GitHub Productivity Widget for code-Buddy Dashboard.
Displays repository tree, Issues & PRs tab with AI summaries, and Git panel (clone, commit, push, pull, branch).
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QTabWidget, QTextEdit, QSplitter, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from dev_tools.github_integration.github_manager import GitHubManager

class GitHubWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.manager = GitHubManager(db_manager)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("GitHub Integration & Workspace"))

        btn_refresh = QPushButton("Sync GitHub")
        btn_refresh.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        btn_refresh.clicked.connect(self._refresh)
        header.addWidget(btn_refresh)

        layout.addLayout(header)

        tabs = QTabWidget()

        # Tab 1: Repos & Issues/PRs
        repo_tab = QWidget()
        repo_layout = QVBoxLayout(repo_tab)

        splitter = QSplitter(Qt.Horizontal)
        self.repo_list = QListWidget()
        self.repo_list.itemClicked.connect(self._on_repo_selected)
        splitter.addWidget(self.repo_list)

        self.issue_text = QTextEdit()
        self.issue_text.setPlaceholderText("Select a repository to view Issues, PRs, and AI Summaries...")
        splitter.addWidget(self.issue_text)

        splitter.setSizes([320, 480])
        repo_layout.addWidget(splitter)
        tabs.addTab(repo_tab, "Repos & Issues")

        # Tab 2: Git Operations Panel
        git_tab = QWidget()
        git_layout = QVBoxLayout(git_tab)

        git_row = QHBoxLayout()
        self.git_cmd_input = QLineEdit()
        self.git_cmd_input.setPlaceholderText("Enter Git command (e.g. status, pull, branch, log)...")
        git_row.addWidget(self.git_cmd_input)

        btn_exec_git = QPushButton("⚡ Execute Git")
        btn_exec_git.clicked.connect(self._exec_git)
        git_row.addWidget(btn_exec_git)

        git_layout.addLayout(git_row)

        self.git_output = QTextEdit()
        self.git_output.setPlaceholderText("Git command execution output will appear here...")
        git_layout.addWidget(self.git_output)

        tabs.addTab(git_tab, "💻 Local Git Commands")

        layout.addWidget(tabs)
        self._refresh()

    def _refresh(self):
        repos = self.manager.list_repositories()
        self.repo_list.clear()
        for r in repos:
            text = f"⭐ {r['name']} ({r['stars']} stars)\n{r['description']}"
            item = QListWidgetItem(text)
            self.repo_list.addItem(item)

    def _on_repo_selected(self, item: QListWidgetItem):
        data = self.manager.get_issues_and_prs("code-Buddy")
        out = "### 🐛 Open Issues:\n"
        for iss in data["issues"]:
            out += f"- **#{iss['id']} {iss['title']}** (By: {iss['author']})\n  AI Summary: {iss['summary']}\n\n"
        out += "\n### 🔀 Pull Requests:\n"
        for pr in data["prs"]:
            out += f"- **#{pr['id']} {pr['title']}** [{pr['status'].upper()}]\n  AI Summary: {pr['summary']}\n"
        self.issue_text.setText(out)

    def _exec_git(self):
        cmd = self.git_cmd_input.text().strip()
        if not cmd:
            cmd = "status"
        res = self.manager.run_git_command(".", cmd)
        self.git_output.setText(res.get("output", "Git command finished."))
