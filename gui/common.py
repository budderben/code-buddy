"""
Design system, theme QSS, glassmorphism tokens, and color palettes for code-Buddy.
"""
from PySide6.QtWidgets import QGraphicsDropShadowEffect
from PySide6.QtGui import QColor

# Color Tokens
DARK_BG = "rgba(22, 24, 34, 0.92)"
DARK_PANEL = "rgba(30, 34, 48, 0.85)"
DARK_ACCENT = "#7C3AED"        # Vivid violet
DARK_ACCENT_HOVER = "#8B5CF6"
DARK_TEXT_PRIMARY = "#F3F4F6"
DARK_TEXT_SECONDARY = "#9CA3AF"
DARK_BORDER = "rgba(255, 255, 255, 0.12)"

DARK_THEME_QSS = f"""
QMainWindow, QDialog {{
    background-color: #12141D;
    color: {DARK_TEXT_PRIMARY};
    font-family: 'Segoe UI', 'Ubuntu', sans-serif;
}}

QWidget {{
    color: {DARK_TEXT_PRIMARY};
    font-family: 'Segoe UI', 'Ubuntu', sans-serif;
    font-size: 13px;
}}

QFrame#GlassPanel {{
    background-color: {DARK_PANEL};
    border: 1px solid {DARK_BORDER};
    border-radius: 12px;
}}

QPushButton {{
    background-color: #2D3248;
    color: #FFFFFF;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: {DARK_ACCENT};
    border-color: {DARK_ACCENT_HOVER};
}}

QPushButton:pressed {{
    background-color: #6D28D9;
}}

QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: #1A1D2B;
    border: 1px solid {DARK_BORDER};
    border-radius: 8px;
    padding: 8px;
    color: #FFFFFF;
    selection-background-color: {DARK_ACCENT};
}}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border: 1px solid {DARK_ACCENT_HOVER};
}}

QListWidget {{
    background-color: #181B28;
    border: 1px solid {DARK_BORDER};
    border-radius: 8px;
    padding: 4px;
}}

QListWidget::item {{
    padding: 8px;
    border-radius: 6px;
    margin-bottom: 2px;
}}

QListWidget::item:hover {{
    background-color: rgba(124, 58, 237, 0.2);
}}

QListWidget::item:selected {{
    background-color: {DARK_ACCENT};
    color: #FFFFFF;
}}

QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 0px;
}}

QScrollBar::handle:vertical {{
    background: rgba(255, 255, 255, 0.2);
    min-height: 20px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical:hover {{
    background: {DARK_ACCENT};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QTabWidget::pane {{
    border: 1px solid {DARK_BORDER};
    border-radius: 8px;
    background-color: #1A1D2B;
}}

QTabBar::tab {{
    background: #232738;
    color: {DARK_TEXT_SECONDARY};
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 4px;
}}

QTabBar::tab:selected {{
    background: {DARK_ACCENT};
    color: #FFFFFF;
    font-weight: bold;
}}
"""

def create_drop_shadow(parent, blur_radius=20, offset_y=4, opacity=120) -> QGraphicsDropShadowEffect:
    shadow = QGraphicsDropShadowEffect(parent)
    shadow.setBlurRadius(blur_radius)
    shadow.setYOffset(offset_y)
    shadow.setXOffset(0)
    shadow.setColor(QColor(0, 0, 0, opacity))
    return shadow
