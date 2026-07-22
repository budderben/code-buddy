"""
Desktop Pet Window for code-Buddy.
Provides a floating, transparent, draggable window with screen physics, desktop roaming, mouse tracking,
and context menu integration.
"""
import random
from PySide6.QtWidgets import QWidget, QMenu
from PySide6.QtGui import QPainter, QCursor, QAction
from PySide6.QtCore import Qt, QTimer, QPoint, QRect, QPointF

from .pet_renderer import PetRenderer
from .speech_bubble import SpeechBubble

class DesktopPetWindow(QWidget):
    def __init__(self, db_manager=None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.renderer = PetRenderer()
        self.speech_bubble = SpeechBubble()

        # Window Flags & Attributes
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(140, 140)

        # Dragging & Physics state
        self.is_dragging = False
        self.drag_offset = QPoint()
        self.velocity = QPointF(0.0, 0.0)
        self.is_falling = False
        self.follow_mouse_enabled = False

        # Desktop bounds
        screen = self.screen()
        if screen:
            self.screen_geo = screen.availableGeometry()
        else:
            self.screen_geo = QRect(0, 0, 1920, 1080)

        # Initial Position (bottom right corner above taskbar)
        self.move(self.screen_geo.width() - 180, self.screen_geo.height() - 180)

        # Animation & Physics Timers
        self.physics_timer = QTimer(self)
        self.physics_timer.timeout.connect(self._update_physics)
        self.physics_timer.start(30)  # ~33 FPS physics loop

        self.behavior_timer = QTimer(self)
        self.behavior_timer.timeout.connect(self._random_behavior)
        self.behavior_timer.start(8000)  # Change behavior every 8 seconds

        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self._trigger_blink)
        self.blink_timer.start(4000)

        # Signal handlers / External window references
        self.chat_window_callback = None
        self.dashboard_callback = None
        self.settings_callback = None

        self.say("Hello! I'm code-Buddy, your AI assistant!")

    def say(self, text: str, duration_ms: int = 4000):
        """Display a speech bubble next to the pet."""
        self.speech_bubble.show_message(text, duration_ms, self.pos())

    # --- Behavior & State Logic ---
    def _random_behavior(self):
        if self.is_dragging or self.is_falling:
            return

        choices = ["Idle", "Walk", "LookMouse", "Sit", "Wave"]
        action = random.choice(choices)

        if action == "Walk":
            dx = random.choice([-2.0, -1.0, 1.0, 2.0])
            self.velocity = QPointF(dx, 0.0)
            self.renderer.set_mood("Happy")
        elif action == "LookMouse":
            self.velocity = QPointF(0, 0)
            self.renderer.set_mood("Curious")
        elif action == "Sit":
            self.velocity = QPointF(0, 0)
            self.renderer.set_mood("Working")
        elif action == "Wave":
            self.velocity = QPointF(0, 0)
            self.renderer.set_mood("Celebrating")
            self.say("You're doing great! Keep going!", 3000)

    def _trigger_blink(self):
        self.renderer.blink_state = True
        self.update()
        QTimer.singleShot(180, self._end_blink)

    def _end_blink(self):
        self.renderer.blink_state = False
        self.update()

    def set_mood(self, mood: str):
        self.renderer.set_mood(mood)
        self.update()

    # --- Physics & Mouse Loop ---
    def _update_physics(self):
        # 1. Update cursor tracking
        cursor_pos = QCursor.pos()
        self.renderer.set_target_cursor(self.pos(), cursor_pos)

        # 2. Mouse follow mode
        if self.follow_mouse_enabled and not self.is_dragging:
            dx = cursor_pos.x() - (self.x() + 70)
            dy = cursor_pos.y() - (self.y() + 70)
            dist = (dx**2 + dy**2)**0.5
            if dist > 80:
                self.velocity = QPointF(dx * 0.05, dy * 0.05)

        # 3. Apply velocity
        if not self.is_dragging:
            new_x = self.x() + self.velocity.x()
            new_y = self.y() + self.velocity.y()

            # Boundary Collision
            max_x = self.screen_geo.width() - self.width()
            max_y = self.screen_geo.height() - self.height()

            if new_x < self.screen_geo.x():
                new_x = self.screen_geo.x()
                self.velocity.setX(-self.velocity.x() * 0.5)
            elif new_x > max_x:
                new_x = max_x
                self.velocity.setX(-self.velocity.x() * 0.5)

            if new_y < self.screen_geo.y():
                new_y = self.screen_geo.y()
                self.velocity.setY(0)
            elif new_y > max_y:
                new_y = max_y
                self.velocity.setY(0)

            # Damping / Friction
            self.velocity.setX(self.velocity.x() * 0.92)
            self.velocity.setY(self.velocity.y() * 0.92)

            self.move(int(new_x), int(new_y))

        self.update()

    # --- Mouse Drag & Events ---
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = True
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.renderer.set_mood("Excited")
            event.accept()

    def mouseMoveEvent(self, event):
        if self.is_dragging and event.buttons() & Qt.LeftButton:
            new_pos = event.globalPosition().toPoint() - self.drag_offset
            self.move(new_pos)
            if self.speech_bubble.isVisible():
                self.speech_bubble.move(new_pos.x() - 20, new_pos.y() - 60)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.is_dragging:
            self.is_dragging = False
            self.renderer.set_mood("Happy")
            event.accept()

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1A1D2B;
                color: #FFFFFF;
                border: 1px solid rgba(124, 58, 237, 0.4);
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #7C3AED;
            }
        """)

        chat_act = QAction("💬 Open AI Assistant", self)
        chat_act.triggered.connect(lambda: self.chat_window_callback() if self.chat_window_callback else None)
        menu.addAction(chat_act)

        dash_act = QAction("📊 Open Desktop Dashboard", self)
        dash_act.triggered.connect(lambda: self.dashboard_callback() if self.dashboard_callback else None)
        menu.addAction(dash_act)

        follow_act = QAction("✨ Toggle Follow Mouse", self)
        follow_act.setCheckable(True)
        follow_act.setChecked(self.follow_mouse_enabled)
        follow_act.triggered.connect(self._toggle_follow_mouse)
        menu.addAction(follow_act)

        menu.addSeparator()

        mood_menu = menu.addMenu("🎭 Mood")
        for m in ["Happy", "Coding", "Studying", "Curious", "Excited", "Sleeping", "Celebrating"]:
            act = QAction(m, self)
            act.triggered.connect(lambda checked=False, mood=m: self.set_mood(mood))
            mood_menu.addAction(act)

        menu.addSeparator()

        settings_act = QAction("⚙️ Settings", self)
        settings_act.triggered.connect(lambda: self.settings_callback() if self.settings_callback else None)
        menu.addAction(settings_act)

        quit_act = QAction("❌ Quit code-Buddy", self)
        quit_act.triggered.connect(self.close)
        menu.addAction(quit_act)

        menu.exec(event.globalPos())

    def _toggle_follow_mouse(self):
        self.follow_mouse_enabled = not self.follow_mouse_enabled
        if self.follow_mouse_enabled:
            self.say("I'm following your mouse!")

    def paintEvent(self, event):
        painter = QPainter(self)
        self.renderer.draw(painter, self.width(), self.height())
