"""
AI Image Captioning Widget for code-Buddy Dashboard.
Supports drag-and-drop image analysis, prompt presets (Caption, Objects, UI Elements, Alt Text, Chart Summary), and preview.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QComboBox, QFileDialog, QMessageBox, QSplitter, QStyle
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QImage
from PIL import Image

from ai.image_caption.image_captioner import ImageCaptioner

class ImageCaptionWidget(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.captioner = ImageCaptioner(db_manager)
        self.current_image_path = None
        self.setAcceptDrops(True)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Header controls
        header = QHBoxLayout()
        header.addWidget(QLabel("Local AI Image Understanding & Captioning"))

        header.addWidget(QLabel("Analysis Mode:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems([
            "Describe Image", "Detect Objects", "Identify UI Elements",
            "Explain Diagram / Chart", "Generate Alt Text"
        ])
        header.addWidget(self.mode_combo)

        btn_open = QPushButton("Load Image")
        btn_open.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        btn_open.clicked.connect(self._browse_image)
        header.addWidget(btn_open)

        btn_run = QPushButton("Analyze Image")
        btn_run.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogInfoView))
        btn_run.clicked.connect(self._analyze)
        header.addWidget(btn_run)

        layout.addLayout(header)

        # Drop banner & Splitter
        splitter = QSplitter(Qt.Horizontal)

        # Left = Image Preview Box
        self.preview_label = QLabel("Drag & Drop Image Here\n(PNG, JPG, BMP, WEBP, TIFF)", self)
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("border: 2px dashed #7C3AED; border-radius: 8px; color: #A78BFA; background: rgba(124, 58, 237, 0.1); font-size: 14px;")
        splitter.addWidget(self.preview_label)

        # Right = Analysis Output
        self.output_text = QTextEdit()
        self.output_text.setPlaceholderText("Image understanding analysis results will appear here...")
        splitter.addWidget(self.output_text)

        splitter.setSizes([350, 450])
        layout.addWidget(splitter)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path:
                self._load_image(file_path)
                break

    def _browse_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Image File", "", "Images (*.png *.jpg *.jpeg *.bmp *.webp *.tiff)")
        if file_path:
            self._load_image(file_path)

    def _load_image(self, file_path: str):
        self.current_image_path = file_path
        pix = QPixmap(file_path)
        if not pix.isNull():
            scaled = pix.scaled(320, 320, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.preview_label.setPixmap(scaled)
            self._analyze()

    def _analyze(self):
        if not self.current_image_path:
            QMessageBox.warning(self, "No Image", "Please load an image first.")
            return

        mode = self.mode_combo.currentText()
        res = self.captioner.analyze_image(self.current_image_path, task_mode=mode)
        if res.get("success"):
            self.output_text.setText(res["analysis"])
        else:
            QMessageBox.warning(self, "Analysis Error", f"Error: {res.get('error')}")
