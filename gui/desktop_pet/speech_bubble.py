"""
Speech Bubble Overlay for code-Buddy Desktop Pet.
"""
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QGraphicsDropShadowEffect
from PySide6.QtGui import QColor
from PySide6.QtCore import Qt, QTimer, QPoint

class SpeechBubble(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.SubWindow)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(12, 10, 12, 10)

        self.label = QLabel("", self)
        self.label.setWordWrap(True)
        self.label.setStyleSheet("""
            QLabel {
                background-color: rgba(26, 29, 43, 0.92);
                color: #FFFFFF;
                border: 1px solid rgba(124, 58, 237, 0.6);
                border-radius: 10px;
                padding: 8px 12px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
                font-weight: 500;
            }
        """)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 140))
        self.label.setGraphicsEffect(shadow)

        self.layout.addWidget(self.label)

        self.full_text = ""
        self.current_idx = 0
        self.type_timer = QTimer(self)
        self.type_timer.timeout.connect(self._type_next_char)

        self.auto_hide_timer = QTimer(self)
        self.auto_hide_timer.setSingleShot(True)
        self.auto_hide_timer.timeout.connect(self.hide)

    def show_message(self, text: str, duration_ms: int = 4000, pet_pos: QPoint = QPoint(0,0)):
        self.full_text = text
        self.current_idx = 0
        self.label.setText("")
        self.adjustSize()
        
        # Position above pet
        self.move(pet_pos.x() - 20, pet_pos.y() - 60)
        self.show()
        self.raise_()

        self.type_timer.start(25)  # 25ms typing speed
        self.auto_hide_timer.start(duration_ms + len(text) * 25)

    def _type_next_char(self):
        if self.current_idx <= len(self.full_text):
            self.label.setText(self.full_text[:self.current_idx])
            self.current_idx += 1
            self.adjustSize()
        else:
            self.type_timer.stop()
