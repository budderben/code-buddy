"""
PDF Summarization Widget for code-Buddy Dashboard.
Supports loading local PDFs, multi-style AI summaries, passage highlighting, document search, and flashcard generation.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QComboBox, QFileDialog, QMessageBox, QLineEdit, QSplitter, QStyle
)
from PySide6.QtCore import Qt

from ai.pdf_summary.pdf_summarizer import PDFSummarizer

class PDFWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.summarizer = PDFSummarizer(db_manager)
        self.current_pdf_data = None
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Header controls
        header = QHBoxLayout()
        header.addWidget(QLabel("AI PDF Summarization & Revision Notes"))

        btn_open = QPushButton("Load PDF File")
        btn_open.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        btn_open.clicked.connect(self._load_pdf)
        header.addWidget(btn_open)

        layout.addLayout(header)

        # Settings bar
        opts_bar = QHBoxLayout()
        opts_bar.addWidget(QLabel("Summary Style:"))
        self.style_combo = QComboBox()
        self.style_combo.addItems([
            "Executive Summary", "Bullet Summary", "Key Concepts & Definitions",
            "Action Items", "Exam Revision Notes"
        ])
        opts_bar.addWidget(self.style_combo)

        opts_bar.addWidget(QLabel("Length:"))
        self.length_combo = QComboBox()
        self.length_combo.addItems(["Short", "Medium", "Detailed"])
        opts_bar.addWidget(self.length_combo)

        btn_sum = QPushButton("Summarize PDF")
        btn_sum.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogInfoView))
        btn_sum.clicked.connect(self._summarize)
        opts_bar.addWidget(btn_sum)

        btn_fc = QPushButton("Generate Flashcards")
        btn_fc.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))
        btn_fc.clicked.connect(self._generate_cards)
        opts_bar.addWidget(btn_fc)

        layout.addLayout(opts_bar)

        # Splitter: Left = Raw PDF Text / Search, Right = AI Summary & Notes
        splitter = QSplitter(Qt.Horizontal)

        # Left side
        left_box = QWidget()
        left_layout = QVBoxLayout(left_box)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search within PDF...")
        self.search_input.textChanged.connect(self._search_pdf)
        search_row.addWidget(self.search_input)
        left_layout.addLayout(search_row)

        self.pdf_text_area = QTextEdit()
        self.pdf_text_area.setPlaceholderText("PDF text content will appear here...")
        left_layout.addWidget(self.pdf_text_area)
        splitter.addWidget(left_box)

        # Right side
        right_box = QWidget()
        right_layout = QVBoxLayout(right_box)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(QLabel("AI Generated Summary & Citations"))
        
        self.summary_text_area = QTextEdit()
        self.summary_text_area.setPlaceholderText("Summary results will appear here...")
        right_layout.addWidget(self.summary_text_area)
        splitter.addWidget(right_box)

        splitter.setSizes([350, 450])
        layout.addWidget(splitter)

    def _load_pdf(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open PDF File", "", "PDF Files (*.pdf)")
        if file_path:
            res = self.summarizer.extract_pdf_text(file_path)
            if res.get("success"):
                self.current_pdf_data = res
                self.pdf_text_area.setText(res["full_text"])
                QMessageBox.information(self, "PDF Loaded", f"Successfully loaded {res['title']} ({res['total_pages']} pages).")
            else:
                QMessageBox.warning(self, "PDF Error", f"Failed to read PDF: {res.get('error')}")

    def _summarize(self):
        if not self.current_pdf_data:
            QMessageBox.warning(self, "No PDF", "Please load a PDF file first.")
            return

        style = self.style_combo.currentText()
        length = self.length_combo.currentText()
        res = self.summarizer.generate_summary(self.current_pdf_data["full_text"], summary_style=style, length=length)

        out = res["summary"] + "\n\n### Citations & Passages:\n"
        for cit in res.get("citations", []):
            out += f"- Page {cit['page']}: \"{cit['passage']}\"\n"

        self.summary_text_area.setText(out)

    def _generate_cards(self):
        if not self.current_pdf_data:
            QMessageBox.warning(self, "No PDF", "Please load a PDF file first.")
            return
        cards = self.summarizer.generate_flashcards(self.current_pdf_data["full_text"], deck_name=self.current_pdf_data["title"])
        QMessageBox.information(self, "Flashcards Generated", f"Created and saved {len(cards)} new Leitner flashcards for deck '{self.current_pdf_data['title']}'!")

    def _search_pdf(self, query: str):
        if not self.current_pdf_data:
            return
        if not query:
            self.pdf_text_area.setText(self.current_pdf_data["full_text"])
            return

        full = self.current_pdf_data["full_text"]
        lines = full.split("\n")
        matching = [l for l in lines if query.lower() in l.lower()]
        self.pdf_text_area.setText(f"=== Search results for '{query}' ===\n\n" + "\n".join(matching))
