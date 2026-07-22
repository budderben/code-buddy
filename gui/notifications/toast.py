"""
Desktop Notification Toast Widget for code-Buddy.
Animates sliding notifications in the corner of the screen.
"""
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QGraphicsDropShadowEffect
from PySide6.QtGui import QColor
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QPoint, QRect

class NotificationToast(QWidget):
    def __init__(self, title: str, message: str, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(300, 80)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)

        panel = QWidget(self)
        panel.setStyleSheet("""
            QWidget {
                background-color: #1A1D2B;
                border: 1px solid #7C3AED;
                border-radius: 10px;
                color: #FFFFFF;
            }
        """)
        panel_layout = QVBoxLayout(panel)

        title_lbl = QLabel(f"🤖 <b>{title}</b>", panel)
        title_lbl.setStyleSheet("color: #A78BFA; font-size: 13px;")
        panel_layout.addWidget(title_lbl)

        msg_lbl = QLabel(message, panel)
        msg_lbl.setStyleSheet("color: #F3F4F6; font-size: 11px;")
        panel_layout.addWidget(msg_lbl)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 140))
        panel.setGraphicsEffect(shadow)

        layout.addWidget(panel)

        # Position in bottom right screen corner
        screen = self.screen()
        geo = screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)
        self.move(geo.width() - 320, geo.height() - 100)

        # Auto dismiss
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.close)
        self.timer.start(4500)
