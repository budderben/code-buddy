"""
Pet Renderer module for code-Buddy.
Supports high-performance programmatic vector rendering with dynamic facial expressions and mouse-tracking pupils,
as well as a fallback loader for custom GIF and PNG sprite animations.
"""
import math
import os
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QColor, QBrush, QPen, QRadialGradient, QMovie, QPixmap
from PySide6.QtCore import Qt, QPoint, QRectF

class PetRenderer:
    def __init__(self):
        self.mood = "Happy"  # Happy, Thinking, Working, Coding, Studying, Curious, Excited, Sleeping, Celebrating, Dizzy
        self.eye_offset = QPoint(0, 0)
        self.blink_state = False
        self.wave_angle = 0
        self.custom_gif: str = ""
        self.movie: QMovie = None

    def set_mood(self, mood: str):
        self.mood = mood

    def set_target_cursor(self, pet_pos: QPoint, cursor_pos: QPoint):
        """Calculate eye pupil offset towards the cursor position."""
        dx = cursor_pos.x() - (pet_pos.x() + 60)
        dy = cursor_pos.y() - (pet_pos.y() + 60)
        dist = math.hypot(dx, dy)
        if dist > 0:
            max_offset = 6.0
            self.eye_offset = QPoint(
                int(round((dx / dist) * min(dist / 20.0, max_offset))),
                int(round((dy / dist) * min(dist / 20.0, max_offset)))
            )

    def draw(self, painter: QPainter, width: int, height: int):
        """Render the programmatic pet character."""
        painter.setRenderHint(QPainter.Antialiasing)

        # Center coordinates
        cx = width / 2.0
        cy = height / 2.0 + 10

        # Colors based on mood
        body_color = QColor(124, 58, 237)      # Violet
        accent_color = QColor(167, 139, 250)   # Light lavender
        visor_color = QColor(15, 23, 42)       # Slate dark
        eye_color = QColor(52, 211, 153)       # Mint green

        if self.mood == "Sleeping":
            body_color = QColor(75, 85, 99)
            eye_color = QColor(156, 163, 175)
        elif self.mood == "Excited" or self.mood == "Celebrating":
            body_color = QColor(236, 72, 153)   # Pink
            eye_color = QColor(250, 204, 21)   # Yellow
        elif self.mood == "Dizzy":
            body_color = QColor(239, 68, 68)    # Red
            eye_color = QColor(248, 113, 113)

        # 1. Outer Glow / Shadow
        painter.setPen(Qt.NoPen)
        shadow_grad = QRadialGradient(cx, cy + 30, 45)
        shadow_grad.setColorAt(0, QColor(0, 0, 0, 80))
        shadow_grad.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(shadow_grad))
        painter.drawEllipse(QRectF(cx - 45, cy + 15, 90, 30))

        # 2. Main Robot Body / Head (Chibi Capsule Body)
        painter.setPen(QPen(QColor(255, 255, 255, 40), 2))
        body_grad = QRadialGradient(cx - 10, cy - 10, 50)
        body_grad.setColorAt(0, body_color.lighter(130))
        body_grad.setColorAt(1, body_color)
        painter.setBrush(QBrush(body_grad))
        painter.drawRoundedRect(QRectF(cx - 35, cy - 40, 70, 70), 24, 24)

        # 3. Ears / Antennas
        painter.setBrush(QBrush(accent_color))
        painter.drawEllipse(QRectF(cx - 42, cy - 20, 10, 16))
        painter.drawEllipse(QRectF(cx + 32, cy - 20, 10, 16))

        # Top Antenna Light
        antenna_pen = QPen(accent_color, 3)
        painter.setPen(antenna_pen)
        painter.drawLine(QPoint(int(cx), int(cy - 40)), QPoint(int(cx), int(cy - 52)))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(eye_color))
        painter.drawEllipse(QRectF(cx - 5, cy - 57, 10, 10))

        # 4. Glass Visor / Screen Face
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1))
        painter.setBrush(QBrush(visor_color))
        painter.drawRoundedRect(QRectF(cx - 27, cy - 30, 54, 38), 12, 12)

        # 5. Eyes & Expression Logic
        painter.setPen(Qt.NoPen)

        if self.mood == "Sleeping":
            # Curved Sleeping Zzz Eyes
            painter.setPen(QPen(eye_color, 3))
            painter.drawLine(QPoint(int(cx - 18), int(cy - 12)), QPoint(int(cx - 6), int(cy - 12)))
            painter.drawLine(QPoint(int(cx + 6), int(cy - 12)), QPoint(int(cx + 18), int(cy - 12)))
        elif self.mood == "Dizzy":
            # Spiral / Cross Eyes
            painter.setPen(QPen(eye_color, 3))
            painter.drawLine(QPoint(int(cx - 18), int(cy - 16)), QPoint(int(cx - 6), int(cy - 6)))
            painter.drawLine(QPoint(int(cx - 18), int(cy - 6)), QPoint(int(cx - 6), int(cy - 16)))
            painter.drawLine(QPoint(int(cx + 6), int(cy - 16)), QPoint(int(cx + 18), int(cy - 6)))
            painter.drawLine(QPoint(int(cx + 6), int(cy - 6)), QPoint(int(cx + 18), int(cy - 16)))
        elif self.blink_state:
            # Blink Bar Eyes
            painter.setPen(QPen(eye_color, 3))
            painter.drawLine(QPoint(int(cx - 18), int(cy - 10)), QPoint(int(cx - 6), int(cy - 10)))
            painter.drawLine(QPoint(int(cx + 6), int(cy - 10)), QPoint(int(cx + 18), int(cy - 10)))
        else:
            # Expressive Glowing Eyes
            left_eye_center = QPoint(int(cx - 12 + self.eye_offset.x()), int(cy - 12 + self.eye_offset.y()))
            right_eye_center = QPoint(int(cx + 12 + self.eye_offset.x()), int(cy - 12 + self.eye_offset.y()))

            painter.setBrush(QBrush(eye_color))
            painter.drawEllipse(QRectF(left_eye_center.x() - 5, left_eye_center.y() - 6, 10, 12))
            painter.drawEllipse(QRectF(right_eye_center.x() - 5, right_eye_center.y() - 6, 10, 12))

            # Eye Highlights
            painter.setBrush(QBrush(QColor(255, 255, 255, 220)))
            painter.drawEllipse(QRectF(left_eye_center.x() - 2, left_eye_center.y() - 4, 3, 3))
            painter.drawEllipse(QRectF(right_eye_center.x() - 2, right_eye_center.y() - 4, 3, 3))

        # 6. Mouth Expression
        painter.setPen(QPen(eye_color, 2))
        if self.mood == "Happy" or self.mood == "Excited" or self.mood == "Celebrating":
            # Happy Curve Mouth
            painter.drawArc(QRectF(cx - 6, cy - 8, 12, 10), 180 * 16, 180 * 16)
        elif self.mood == "Thinking" or self.mood == "Curious":
            # Dot Mouth
            painter.setBrush(QBrush(eye_color))
            painter.drawEllipse(QRectF(cx - 2, cy - 2, 4, 4))
        elif self.mood == "Coding" or self.mood == "Working" or self.mood == "Studying":
            # Small Concentrated Bar
            painter.drawLine(QPoint(int(cx - 4), int(cy)), QPoint(int(cx + 4), int(cy)))

        # 7. Hands / Limbs
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(accent_color))
        # Left Hand
        painter.drawEllipse(QRectF(cx - 44, cy + 2, 10, 10))
        # Right Hand (Waving or normal)
        right_hand_y = cy + 2 - (math.sin(self.wave_angle) * 8 if self.mood == "Celebrating" else 0)
        painter.drawEllipse(QRectF(cx + 34, right_hand_y, 10, 10))
