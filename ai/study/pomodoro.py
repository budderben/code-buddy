"""
Pomodoro Timer engine for code-Buddy ADHD Study Mode.
"""
from PySide6.QtCore import QObject, QTimer, Signal
from database.db_manager import DatabaseManager
from database.models import StudySession

class PomodoroTimer(QObject):
    tick = Signal(int, int)              # minutes, seconds
    session_completed = Signal(str, int)  # session_type, xp_earned
    break_started = Signal(str)          # "short_break" or "long_break"

    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.work_duration = 25 * 60     # 25 minutes in seconds
        self.short_break = 5 * 60        # 5 minutes
        self.long_break = 15 * 60        # 15 minutes
        
        self.remaining_seconds = self.work_duration
        self.current_state = "work"      # "work", "short_break", "long_break"
        self.completed_pomodoros = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_tick)

    def start(self):
        if not self.timer.isActive():
            self.timer.start(1000)

    def pause(self):
        self.timer.stop()

    def reset(self):
        self.timer.stop()
        self.current_state = "work"
        self.remaining_seconds = self.work_duration
        self.emit_time()

    def _on_tick(self):
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.emit_time()
        else:
            self.timer.stop()
            self._handle_session_end()

    def emit_time(self):
        mins = self.remaining_seconds // 60
        secs = self.remaining_seconds % 60
        self.tick.emit(mins, secs)

    def _handle_session_end(self):
        if self.current_state == "work":
            self.completed_pomodoros += 1
            xp = 100
            session = StudySession(
                duration_minutes=self.work_duration // 60,
                session_type="pomodoro",
                xp_earned=xp,
                notes=f"Completed Pomodoro #{self.completed_pomodoros}"
            )
            self.db.add_study_session(session)
            self.session_completed.emit("Work Session Complete!", xp)

            # Determine next break
            if self.completed_pomodoros % 4 == 0:
                self.current_state = "long_break"
                self.remaining_seconds = self.long_break
                self.break_started.emit("Take a well-deserved 15-minute long break!")
            else:
                self.current_state = "short_break"
                self.remaining_seconds = self.short_break
                self.break_started.emit("Take a quick 5-minute break to stretch!")
        else:
            self.current_state = "work"
            self.remaining_seconds = self.work_duration
            self.session_completed.emit("Break Over!", 0)

        self.emit_time()
