"""
Settings Dialog for code-Buddy.
Includes tabs for General/Theme, AI Model & Ollama Endpoint, Voice, Plugins, and Database Backup.
"""
import shutil
from PySide6.QtWidgets import (
    QDialog, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QCheckBox, QPushButton, QFileDialog, QMessageBox
)
from database.db_manager import DatabaseManager
from gui.common import DARK_THEME_QSS

class SettingsDialog(QDialog):
    def __init__(self, db_manager: DatabaseManager, voice_mgr=None, plugin_mgr=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.voice_mgr = voice_mgr
        self.plugin_mgr = plugin_mgr

        self.setWindowTitle("code-Buddy Settings")
        self.resize(620, 460)
        self.setStyleSheet(DARK_THEME_QSS)

        layout = QVBoxLayout(self)

        self.tabs = QTabWidget(self)

        # Tab 1: General & Theme
        gen_tab = QWidget()
        gen_layout = QVBoxLayout(gen_tab)
        gen_layout.setSpacing(12)

        theme_row = QHBoxLayout()
        theme_row.addWidget(QLabel("UI Theme:", gen_tab))
        self.theme_combo = QComboBox(gen_tab)
        self.theme_combo.addItems(["Dark Glass (Default)", "Light Mode"])
        theme_row.addWidget(self.theme_combo)
        gen_layout.addLayout(theme_row)

        self.startup_cb = QCheckBox("Launch code-Buddy on system startup", gen_tab)
        gen_layout.addWidget(self.startup_cb)

        self.topmost_cb = QCheckBox("Keep Desktop Pet always on top", gen_tab)
        self.topmost_cb.setChecked(True)
        gen_layout.addWidget(self.topmost_cb)

        from PySide6.QtWidgets import QStyle

        gen_layout.addStretch()
        idx_gen = self.tabs.addTab(gen_tab, "General")
        self.tabs.setTabIcon(idx_gen, self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))

        # Tab 2: AI & Ollama
        ai_tab = QWidget()
        ai_layout = QVBoxLayout(ai_tab)
        ai_layout.setSpacing(12)

        url_row = QHBoxLayout()
        url_row.addWidget(QLabel("Ollama Server URL:", ai_tab))
        self.url_edit = QLineEdit("http://localhost:11434", ai_tab)
        url_row.addWidget(self.url_edit)
        ai_layout.addLayout(url_row)

        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("Default Model:", ai_tab))
        self.model_edit = QLineEdit("qwen2.5:latest", ai_tab)
        model_row.addWidget(self.model_edit)
        ai_layout.addLayout(model_row)

        ai_layout.addStretch()
        idx_ai = self.tabs.addTab(ai_tab, "AI & Models")
        self.tabs.setTabIcon(idx_ai, self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogInfoView))

        # Tab 3: Voice & Audio
        voice_tab = QWidget()
        voice_layout = QVBoxLayout(voice_tab)
        voice_layout.setSpacing(12)

        self.tts_enable_cb = QCheckBox("Enable Text-to-Speech (TTS) Voice Responses", voice_tab)
        if self.voice_mgr:
            self.tts_enable_cb.setChecked(self.voice_mgr.tts_enabled)
        else:
            self.tts_enable_cb.setChecked(True)
        voice_layout.addWidget(self.tts_enable_cb)

        engine_row = QHBoxLayout()
        engine_row.addWidget(QLabel("TTS Speech Engine:", voice_tab))
        self.engine_combo = QComboBox(voice_tab)
        self.engine_combo.addItems(["espeak-ng (Fast)", "piper (Neural TTS)"])
        engine_row.addWidget(self.engine_combo)
        voice_layout.addLayout(engine_row)

        voice_layout.addStretch()
        idx_voice = self.tabs.addTab(voice_tab, "Voice & Audio")
        self.tabs.setTabIcon(idx_voice, self.style().standardIcon(QStyle.StandardPixmap.SP_MediaVolume))

        # Tab 4: Plugins
        plugins_tab = QWidget()
        plugins_layout = QVBoxLayout(plugins_tab)
        plugins_layout.setSpacing(12)

        if self.plugin_mgr and self.plugin_mgr.plugins:
            for p_name, p_inst in self.plugin_mgr.plugins.items():
                cb = QCheckBox(f"{p_name} — {p_inst.description}", plugins_tab)
                cb.setChecked(True)
                plugins_layout.addWidget(cb)
        else:
            no_p = QLabel("No active plugins discovered", plugins_tab)
            no_p.setStyleSheet("color: #9CA3AF;")
            plugins_layout.addWidget(no_p)

        plugins_layout.addStretch()
        idx_plug = self.tabs.addTab(plugins_tab, "Plugins")
        self.tabs.setTabIcon(idx_plug, self.style().standardIcon(QStyle.StandardPixmap.SP_CommandLink))

        # Tab 5: Backup & Security
        backup_tab = QWidget()
        backup_layout = QVBoxLayout(backup_tab)
        backup_layout.setSpacing(12)

        btn_backup = QPushButton("Backup Database", backup_tab)
        btn_backup.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        btn_backup.clicked.connect(self._backup_db)
        backup_layout.addWidget(btn_backup)

        btn_restore = QPushButton("Restore Database", backup_tab)
        btn_restore.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        btn_restore.clicked.connect(self._restore_db)
        backup_layout.addWidget(btn_restore)

        backup_layout.addStretch()
        idx_back = self.tabs.addTab(backup_tab, "Backup & Privacy")
        self.tabs.setTabIcon(idx_back, self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))

        layout.addWidget(self.tabs)

        # Save Button
        save_btn = QPushButton("Save Settings", self)
        save_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        save_btn.clicked.connect(self._save_settings)
        layout.addWidget(save_btn)

    def _save_settings(self):
        self.db.update_setting("ollama_url", self.url_edit.text().strip())
        self.db.update_setting("default_model", self.model_edit.text().strip())
        self.db.update_setting("theme", self.theme_combo.currentText())
        if self.voice_mgr:
            self.voice_mgr.tts_enabled = self.tts_enable_cb.isChecked()
            self.voice_mgr.voice_engine = "piper" if "piper" in self.engine_combo.currentText().lower() else "espeak-ng"
        QMessageBox.information(self, "Settings Saved", "Preferences updated successfully!")
        self.accept()


    def _backup_db(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Backup Database", "code_buddy_backup.db", "SQLite DB (*.db)")
        if file_path:
            shutil.copyfile(self.db.db_path, file_path)
            QMessageBox.information(self, "Backup Complete", f"Database backed up to {file_path}")

    def _restore_db(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Restore Database", "", "SQLite DB (*.db)")
        if file_path:
            shutil.copyfile(file_path, self.db.db_path)
            QMessageBox.information(self, "Restore Complete", "Database restored successfully!")
