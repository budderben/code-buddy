"""
OCR Interface Widget for code-Buddy Dashboard.
Supports drag-and-drop image loading, screenshot capture, clipboard OCR, text search, and multi-format export.
"""
from typing import Optional, List, Dict, Any
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QComboBox, QFileDialog, QMessageBox, QLineEdit, QStyle
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage
from PIL import Image
import io

from ai.ocr.ocr_engine import OCREngine

class OCRWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.engine = OCREngine(db_manager)
        self.setAcceptDrops(True)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Header controls
        top_bar = QHBoxLayout()
        top_bar.addWidget(QLabel("Optical Character Recognition (OCR)"))
        
        top_bar.addWidget(QLabel("Language:"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["eng (English)", "deu (German)", "fra (French)", "spa (Spanish)", "chi_sim (Chinese)"])
        top_bar.addWidget(self.lang_combo)

        btn_browse = QPushButton("Open File")
        btn_browse.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        btn_browse.clicked.connect(self._browse_file)
        top_bar.addWidget(btn_browse)

        btn_clip = QPushButton("Clipboard OCR")
        btn_clip.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView))
        btn_clip.clicked.connect(self._ocr_from_clipboard)
        top_bar.addWidget(btn_clip)

        btn_screen = QPushButton("Screenshot OCR")
        btn_screen.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))
        btn_screen.clicked.connect(self._ocr_from_screenshot)
        top_bar.addWidget(btn_screen)

        layout.addLayout(top_bar)

        # Drag and Drop info banner
        self.drop_label = QLabel("Drag & drop an image (PNG, JPG, BMP, TIFF, PDF) here to extract text", self)
        self.drop_label.setAlignment(Qt.AlignCenter)
        self.drop_label.setStyleSheet("border: 2px dashed #7C3AED; border-radius: 8px; padding: 12px; color: #A78BFA; background: rgba(124, 58, 237, 0.1);")
        layout.addWidget(self.drop_label)

        # Search bar within extracted text
        search_bar = QHBoxLayout()
        search_bar.addWidget(QLabel("Search in Text:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filter extracted text...")
        self.search_input.textChanged.connect(self._filter_text)
        search_bar.addWidget(self.search_input)
        layout.addLayout(search_bar)

        # Output text area
        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText("Extracted text will appear here...")
        layout.addWidget(self.text_area)

        # Export bar
        export_bar = QHBoxLayout()
        export_bar.addWidget(QLabel("Export Format:"))
        self.export_combo = QComboBox()
        self.export_combo.addItems(["TXT", "Markdown (.md)", "JSON", "PDF"])
        export_bar.addWidget(self.export_combo)

        btn_export = QPushButton("Export Result")
        btn_export.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        btn_export.clicked.connect(self._export_result)
        export_bar.addWidget(btn_export)
        layout.addLayout(export_bar)

        self.full_extracted_text = ""

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path:
                self._process_file(file_path)
                break

    def _browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Image or PDF for OCR", "", "Images & PDF (*.png *.jpg *.jpeg *.bmp *.tiff *.pdf)"
        )
        if file_path:
            self._process_file(file_path)

    def _process_file(self, file_path: str):
        lang = self.lang_combo.currentText().split()[0]
        res = self.engine.extract_text_from_file(file_path, lang=lang)
        if res.get("success"):
            self.full_extracted_text = res["text"]
            self.text_area.setText(self.full_extracted_text)
            self.drop_label.setText(f"📄 Loaded: {file_path}")
        else:
            QMessageBox.warning(self, "OCR Error", f"Failed to extract text: {res.get('error')}")

    def _ocr_from_clipboard(self):
        clipboard = QGuiApplication.clipboard()
        mime = clipboard.mimeData()
        if mime.hasImage():
            qimage = clipboard.image()
            pil_img = self._qimage_to_pil(qimage)
            if pil_img:
                lang = self.lang_combo.currentText().split()[0]
                res = self.engine.extract_from_pil_image(pil_img, lang=lang, source_type="clipboard")
                if res.get("success"):
                    self.full_extracted_text = res["text"]
                    self.text_area.setText(self.full_extracted_text)
                    self.drop_label.setText("📋 Clipboard Image Processed")
                else:
                    QMessageBox.warning(self, "OCR Error", f"Failed: {res.get('error')}")
        else:
            QMessageBox.information(self, "Clipboard OCR", "No image found in clipboard.")

    def _ocr_from_screenshot(self):
        screen = QGuiApplication.primaryScreen()
        if screen:
            pixmap = screen.grabWindow(0)
            qimage = pixmap.toImage()
            pil_img = self._qimage_to_pil(qimage)
            if pil_img:
                lang = self.lang_combo.currentText().split()[0]
                res = self.engine.extract_from_pil_image(pil_img, lang=lang, source_type="screenshot")
                if res.get("success"):
                    self.full_extracted_text = res["text"]
                    self.text_area.setText(self.full_extracted_text)
                    self.drop_label.setText("📸 Screenshot Capture Processed")

    def _qimage_to_pil(self, qimage: QImage) -> Optional[Image.Image]:
        buffer = qimage.bits()
        try:
            img = Image.frombytes("RGBA", (qimage.width(), qimage.height()), buffer.tobytes())
            return img.convert("RGB")
        except Exception:
            return None

    def _filter_text(self, text: str):
        if not text:
            self.text_area.setText(self.full_extracted_text)
            return
        lines = self.full_extracted_text.split("\n")
        matching = [l for l in lines if text.lower() in l.lower()]
        self.text_area.setText("\n".join(matching))

    def _export_result(self):
        text = self.text_area.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Export", "No text to export.")
            return

        fmt = self.export_combo.currentText().split()[0].lower()
        ext_map = {"txt": "Text File (*.txt)", "markdown": "Markdown (*.md)", "json": "JSON File (*.json)", "pdf": "PDF File (*.pdf)"}
        filter_str = ext_map.get(fmt, "Text File (*.txt)")
        file_path, _ = QFileDialog.getSaveFileName(self, "Export OCR Result", f"ocr_result.{fmt}", filter_str)
        if file_path:
            if self.engine.export_results(text, file_path, format_type=fmt):
                QMessageBox.information(self, "Export Complete", f"Saved OCR results to {file_path}")
            else:
                QMessageBox.warning(self, "Export Error", "Failed to save export file.")
