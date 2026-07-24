"""
Desktop widgets package: system monitor dials, ADHD study timer widget, task checklists, and unified dashboard overlay.
"""
from .dashboard import DashboardOverlay
from .system_widget import SystemMonitorWidget
from .study_widget import StudyWidget
from .flashcard_widget import FlashcardWidget

__all__ = ["DashboardOverlay", "SystemMonitorWidget", "StudyWidget", "FlashcardWidget"]
