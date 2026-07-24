"""
Local Document Search Widget for code-Buddy Dashboard.
Enables folder indexing, keyword & semantic document search, previewing, and duplicate document detection.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QTextEdit, QSplitter, QCheckBox, QFileDialog, QMessageBox, QStyle
)
from PySide6.QtCore import Qt
from ai.document_search.doc_search_engine import DocumentSearchEngine

class DocumentSearchWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.engine = DocumentSearchEngine(db_manager)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Header controls
        header = QHBoxLayout()
        header.addWidget(QLabel("Local Document & Semantic Search"))

        btn_index_folder = QPushButton("Index Folder")
        btn_index_folder.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        btn_index_folder.clicked.connect(self._index_folder)
        header.addWidget(btn_index_folder)

        btn_index_file = QPushButton("Index File")
        btn_index_file.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileIcon))
        btn_index_file.clicked.connect(self._index_file)
        header.addWidget(btn_index_file)

        btn_dups = QPushButton("Check Duplicates")
        btn_dups.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))
        btn_dups.clicked.connect(self._check_duplicates)
        header.addWidget(btn_dups)

        layout.addLayout(header)

        # Search Row
        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search documents (PDF, DOCX, TXT, MD, Code)...")
        self.search_input.returnPressed.connect(self._do_search)
        search_row.addWidget(self.search_input)

        self.semantic_cb = QCheckBox("Semantic Search")
        self.semantic_cb.setChecked(True)
        search_row.addWidget(self.semantic_cb)

        btn_search = QPushButton("Search")
        btn_search.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogListView))
        btn_search.clicked.connect(self._do_search)
        search_row.addWidget(btn_search)

        layout.addLayout(search_row)

        # Main splitter: Left = Search Results List, Right = File Preview
        splitter = QSplitter(Qt.Horizontal)

        self.result_list = QListWidget()
        self.result_list.itemClicked.connect(self._on_item_clicked)
        splitter.addWidget(self.result_list)

        self.preview_text = QTextEdit()
        self.preview_text.setPlaceholderText("Select a document from search results to preview content...")
        splitter.addWidget(self.preview_text)

        splitter.setSizes([320, 480])
        layout.addWidget(splitter)

        self.current_results = []

    def _index_folder(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Folder to Index")
        if dir_path:
            res = self.engine.index_directory(dir_path)
            if res.get("success"):
                QMessageBox.information(self, "Indexing Complete", f"Indexed {res['indexed_count']} documents from {dir_path}.")
            else:
                QMessageBox.warning(self, "Indexing Error", f"Error: {res.get('error')}")

    def _index_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Document to Index")
        if file_path:
            res = self.engine.index_file(file_path)
            if res.get("success"):
                QMessageBox.information(self, "File Indexed", f"Successfully indexed {file_path}")

    def _do_search(self):
        query = self.search_input.text().strip()
        if not query:
            return
        results = self.engine.search(query, semantic=self.semantic_cb.isChecked())
        self.current_results = results
        self.result_list.clear()

        if not results:
            self.result_list.addItem("No matching documents found.")
            self.preview_text.clear()
            return

        for item in results:
            text = f"📄 {item['file_name']} [{item['file_type']}]\nPath: {item['file_path']}"
            lw_item = QListWidgetItem(text)
            self.result_list.addItem(lw_item)

    def _on_item_clicked(self, item: QListWidgetItem):
        idx = self.result_list.row(item)
        if 0 <= idx < len(self.current_results):
            data = self.current_results[idx]
            preview = f"=== Document Metadata ===\nName: {data['file_name']}\nType: {data['file_type']}\nPath: {data['file_path']}\nRelevance Score: {data['score']}\n\n=== Content Summary ===\n{data['summary']}"
            self.preview_text.setText(preview)

    def _check_duplicates(self):
        dups = self.engine.find_duplicates()
        if dups:
            msg = "Found Duplicate Documents:\n\n" + "\n".join([f"• Duplicate: {d['duplicate']}\n  Original: {d['original']}" for d in dups])
            QMessageBox.information(self, "Duplicate Documents", msg)
        else:
            QMessageBox.information(self, "Duplicates Check", "No duplicate documents detected in index.")
