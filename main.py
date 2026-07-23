"""
main.py - Entry point for code-Buddy Linux Desktop Companion.
"""
import sys
import os
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QPixmap, QColor, QPainter
from PySide6.QtCore import Qt

from database.db_manager import DatabaseManager
from voice.voice_manager import VoiceManager
from gui.desktop_pet.pet_window import DesktopPetWindow
from gui.chat.chat_window import ChatWindow
from gui.widgets.dashboard import DashboardOverlay
from gui.settings.settings_dialog import SettingsDialog
from gui.notifications.toast import NotificationToast
from plugins.plugin_manager import PluginManager

def create_tray_icon_pixmap() -> QPixmap:
    """Create a clean 32x32 vector tray icon."""
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QColor(124, 58, 237))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(2, 2, 28, 28)
    painter.setBrush(QColor(52, 211, 153))
    painter.drawEllipse(9, 10, 5, 5)
    painter.drawEllipse(18, 10, 5, 5)
    painter.end()
    return pixmap

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("code-Buddy")
    app.setQuitOnLastWindowClosed(False)

    # 1. Initialize Database & Voice Manager
    db_manager = DatabaseManager()
    voice_mgr = VoiceManager()

    # 2. Instantiate Windows & Overlays
    pet_window = DesktopPetWindow(db_manager)
    chat_window = ChatWindow(db_manager)
    
    # 3. Discover and Load Plugins
    plugin_mgr = PluginManager()
    plugin_mgr.discover_and_load({"db": db_manager, "pet": pet_window, "voice": voice_mgr})

    dashboard_overlay = DashboardOverlay(db_manager, pet_window=pet_window, plugin_mgr=plugin_mgr)
    settings_dialog = SettingsDialog(db_manager, voice_mgr=voice_mgr, plugin_mgr=plugin_mgr)

    # 4. Connect Pet Callbacks
    pet_window.chat_window_callback = chat_window.show
    pet_window.dashboard_callback = dashboard_overlay.show
    pet_window.settings_callback = settings_dialog.show


    # 5. Setup System Tray Icon
    tray_icon = QSystemTrayIcon(QIcon(create_tray_icon_pixmap()), app)
    tray_icon.setToolTip("code-Buddy - AI Desktop Companion")

    tray_menu = QMenu()
    tray_menu.setStyleSheet("""
        QMenu {
            background-color: #1A1D2B;
            color: #FFFFFF;
            border: 1px solid #7C3AED;
            border-radius: 6px;
            padding: 4px;
        }
        QMenu::item:selected {
            background-color: #7C3AED;
        }
    """)

    act_pet = tray_menu.addAction("🐾 Show Desktop Pet")
    act_pet.triggered.connect(pet_window.show)

    act_chat = tray_menu.addAction("💬 Open AI Assistant")
    act_chat.triggered.connect(chat_window.show)

    act_dash = tray_menu.addAction("📊 Open Dashboard")
    act_dash.triggered.connect(dashboard_overlay.show)

    act_set = tray_menu.addAction("⚙️ Settings")
    act_set.triggered.connect(settings_dialog.show)

    tray_menu.addSeparator()

    act_quit = tray_menu.addAction("❌ Quit code-Buddy")
    act_quit.triggered.connect(app.quit)

    tray_icon.setContextMenu(tray_menu)
    tray_icon.show()

    # 6. Show Pet on Startup
    pet_window.show()

    # Welcome Toast
    welcome_toast = NotificationToast("code-Buddy Ready", "Your Linux AI desktop companion is active!")
    welcome_toast.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
