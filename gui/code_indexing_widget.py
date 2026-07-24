"""
Code Intelligence Widget for code-Buddy Dashboard.
Supports indexing local project repositories, symbol search (classes, functions), dependency graphs, and AI code explanations.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QTextEdit, QSplitter, QFileDialog, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from dev_tools.code_indexing.code_indexer import CodeIndexer

class CodeIndexingWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.indexer = CodeIndexer(db_manager)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("Local Code Intelligence & Symbol Indexer"))

        btn_index = QPushButton("Index Project Directory")
        btn_index.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        btn_index.clicked.connect(self._index_project)
        header.addWidget(btn_index)

        layout.addLayout(header)

        # Search Bar
        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search code symbols (functions, classes, methods across Python, JS, C++, Go, Java)...")
        self.search_input.returnPressed.connect(self._do_search)
        search_row.addWidget(self.search_input)

        btn_search = QPushButton("Search Symbols")
        btn_search.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogListView))
        btn_search.clicked.connect(self._do_search)
        search_row.addWidget(btn_search)

        layout.addLayout(search_row)

        # Splitter: Left = Symbol List, Right = AI Code Explanation
        splitter = QSplitter(Qt.Horizontal)

        self.symbol_list = QListWidget()
        self.symbol_list.itemClicked.connect(self._on_symbol_selected)
        splitter.addWidget(self.symbol_list)

        self.explanation_text = QTextEdit()
        self.explanation_text.setPlaceholderText("Select a symbol to view AI code explanations and location details...")
        splitter.addWidget(self.explanation_text)

        splitter.setSizes([340, 460])
        layout.addWidget(splitter)

        self.current_symbols = []

    def _index_project(self):
        path = QFileDialog.getExistingDirectory(self, "Select Project Directory to Index")
        if path:
            res = self.indexer.index_project(path)
            if res.get("success"):
                QMessageBox.information(
                    self, "Indexing Complete",
                    f"Indexed {res['indexed_files']} files and extracted {res['symbols_count']} symbols in {path}!"
                )
            else:
                QMessageBox.warning(self, "Indexing Error", f"Error: {res.get('error')}")

    def _do_search(self):
        query = self.search_input.text().strip()
        if not query:
            return

        symbols = self.indexer.search_symbols(query)
        self.current_symbols = symbols
        self.symbol_list.clear()

        if not symbols:
            self.symbol_list.addItem("No code symbols found matching query.")
            self.explanation_text.clear()
            return

        for sym in symbols:
            text = f"🧩 [{sym.symbol_type.upper()}] {sym.symbol_name}\nFile: {sym.file_path} (Line {sym.line_number})"
            item = QListWidgetItem(text)
            self.symbol_list.addItem(item)

    def _on_symbol_selected(self, item: QListWidgetItem):
        idx = self.symbol_list.row(item)
        if 0 <= idx < len(self.current_symbols):
            sym = self.current_symbols[idx]
            explanation = self.indexer.generate_code_explanation(sym.symbol_name)
            out = f"### Symbol: `{sym.symbol_name}`\n"
            out += f"- **Type**: {sym.symbol_type}\n"
            out += f"- **File**: {sym.file_path}\n"
            out += f"- **Line Number**: {sym.line_number}\n\n"
            out += explanation
            self.explanation_text.setText(out)
