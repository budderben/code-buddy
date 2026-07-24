"""
Docker Control Center Widget for code-Buddy Dashboard.
Displays running containers, status badges, start/stop/restart/logs controls, images, and relationship graphs.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QListWidget, QListWidgetItem, QTabWidget, QSplitter, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from dev_tools.docker_manager.docker_controller import DockerController

class DockerWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.controller = DockerController(db_manager)
        self._init_ui()
        self.refresh_all()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("Docker Control Center"))

        btn_refresh = QPushButton("Refresh Status")
        btn_refresh.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        btn_refresh.clicked.connect(self.refresh_all)
        header.addWidget(btn_refresh)

        layout.addLayout(header)

        tabs = QTabWidget()

        # Tab 1: Containers
        cont_tab = QWidget()
        cont_layout = QVBoxLayout(cont_tab)

        splitter = QSplitter(Qt.Horizontal)

        self.container_list = QListWidget()
        self.container_list.itemClicked.connect(self._on_container_selected)
        splitter.addWidget(self.container_list)

        right_box = QWidget()
        right_layout = QVBoxLayout(right_box)

        btn_bar = QHBoxLayout()
        btn_start = QPushButton("Start")
        btn_start.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        btn_start.clicked.connect(lambda: self._action("start"))
        btn_bar.addWidget(btn_start)

        btn_stop = QPushButton("Stop")
        btn_stop.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaStop))
        btn_stop.clicked.connect(lambda: self._action("stop"))
        btn_bar.addWidget(btn_stop)

        btn_restart = QPushButton("Restart")
        btn_restart.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        btn_restart.clicked.connect(lambda: self._action("restart"))
        btn_bar.addWidget(btn_restart)

        btn_logs = QPushButton("Logs")
        btn_logs.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView))
        btn_logs.clicked.connect(lambda: self._action("logs"))
        btn_bar.addWidget(btn_logs)

        right_layout.addLayout(btn_bar)

        self.console = QTextEdit()
        self.console.setPlaceholderText("Select container and click an action or 'Logs'...")
        right_layout.addWidget(self.console)

        splitter.addWidget(right_box)
        splitter.setSizes([340, 460])
        cont_layout.addWidget(splitter)

        tabs.addTab(cont_tab, "Containers")

        # Tab 2: Images
        img_tab = QWidget()
        img_layout = QVBoxLayout(img_tab)
        self.image_list = QListWidget()
        img_layout.addWidget(self.image_list)
        tabs.addTab(img_tab, "Images")

        layout.addWidget(tabs)
        self.current_containers = []

    def refresh_all(self):
        self.current_containers = self.controller.list_containers()
        self.container_list.clear()
        for c in self.current_containers:
            status_icon = "🟢" if "Up" in c['status'] else "🔴"
            text = f"{status_icon} {c['name']} [{c['image']}]\nStatus: {c['status']} | Ports: {c['ports']}"
            item = QListWidgetItem(text)
            self.container_list.addItem(item)

        images = self.controller.list_images()
        self.image_list.clear()
        for img in images:
            self.image_list.addItem(f"📦 {img['repo']}:{img['tag']} (ID: {img['id']}, Size: {img['size']})")

    def _on_container_selected(self, item: QListWidgetItem):
        idx = self.container_list.row(item)
        if 0 <= idx < len(self.current_containers):
            c = self.current_containers[idx]
            self.console.setText(f"=== Container Info ===\nID: {c['id']}\nName: {c['name']}\nImage: {c['image']}\nStatus: {c['status']}\nPorts: {c['ports']}")

    def _action(self, act: str):
        row = self.container_list.currentRow()
        if 0 <= row < len(self.current_containers):
            c = self.current_containers[row]
            res = self.controller.container_action(c["id"], act)
            if act == "logs":
                self.console.setText(res.get("logs", "No logs found."))
            else:
                QMessageBox.information(self, "Docker Action", res.get("output", "Action completed."))
                self.refresh_all()
        else:
            QMessageBox.warning(self, "Warning", "Select a container first.")
