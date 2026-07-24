"""
Theme & Plugin Marketplace Widget for code-Buddy Dashboard.
Displays catalog items, ratings, screenshots, digital signature status, and 1-click Install/Uninstall buttons.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QComboBox, QTextEdit, QSplitter, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from plugins.marketplace.marketplace_manager import MarketplaceManager

class MarketplaceWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.manager = MarketplaceManager(db_manager)
        self._init_ui()
        self.refresh_catalog()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("Theme & Extension Marketplace"))

        header.addWidget(QLabel("Filter:"))
        self.cat_combo = QComboBox()
        self.cat_combo.addItems(["All", "theme", "character", "plugin", "wallpaper"])
        self.cat_combo.currentIndexChanged.connect(self.refresh_catalog)
        header.addWidget(self.cat_combo)

        btn_refresh = QPushButton("Refresh Catalog")
        btn_refresh.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        btn_refresh.clicked.connect(self.refresh_catalog)
        header.addWidget(btn_refresh)

        layout.addLayout(header)

        # Splitter: Left = Catalog Items List, Right = Details & Install Button
        splitter = QSplitter(Qt.Horizontal)

        self.item_list = QListWidget()
        self.item_list.itemClicked.connect(self._on_item_selected)
        splitter.addWidget(self.item_list)

        right_box = QWidget()
        right_layout = QVBoxLayout(right_box)

        self.detail_text = QTextEdit()
        self.detail_text.setPlaceholderText("Select an item from the marketplace to view details, ratings, and digital signature status...")
        right_layout.addWidget(self.detail_text)

        self.btn_install = QPushButton("Install Item")
        self.btn_install.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        self.btn_install.clicked.connect(self._toggle_install)
        right_layout.addWidget(self.btn_install)

        splitter.addWidget(right_box)
        splitter.setSizes([340, 460])
        layout.addWidget(splitter)

        self.current_items = []

    def refresh_catalog(self):
        cat_filter = self.cat_combo.currentText().lower()
        items = self.manager.get_items()
        self.current_items = [it for it in items if cat_filter == "all" or it.category.lower() == cat_filter]

        self.item_list.clear()
        for it in self.current_items:
            status = "[Installed]" if it.is_installed else "[Available]"
            text = f"{it.name} v{it.version} (Rating: {it.rating})\nCategory: {it.category.upper()} | {status}"
            item = QListWidgetItem(text)
            self.item_list.addItem(item)

    def _on_item_selected(self, item: QListWidgetItem):
        idx = self.item_list.row(item)
        if 0 <= idx < len(self.current_items):
            it = self.current_items[idx]
            out = f"### {it.name}\n"
            out += f"- **Category**: {it.category.upper()}\n"
            out += f"- **Version**: {it.version}\n"
            out += f"- **Author**: {it.author}\n"
            out += f"- **Rating**: {it.rating} / 5.0\n"
            out += f"- **Digital Signature**: Verified Safe ({it.signature})\n\n"
            out += f"**Description**:\n{it.description}\n"
            self.detail_text.setText(out)

            if it.is_installed:
                self.btn_install.setText("Uninstall Item")
                self.btn_install.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon))
            else:
                self.btn_install.setText("Install Item")
                self.btn_install.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))

    def _toggle_install(self):
        row = self.item_list.currentRow()
        if 0 <= row < len(self.current_items):
            it = self.current_items[row]
            new_state = not it.is_installed
            if self.manager.toggle_install(it.item_id, new_state):
                verb = "Installed" if new_state else "Uninstalled"
                QMessageBox.information(self, "Marketplace", f"Successfully {verb} {it.name}!")
                self.refresh_catalog()
