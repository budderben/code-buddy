"""
Character Customization & Switcher Widget for code-Buddy Dashboard.
Allows instant switching between 9 companions, editing colors, hats, glasses, accessories, and importing community character packs.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QCheckBox, QSlider, QFileDialog, QMessageBox, QFrame, QSplitter, QStyle
)
from PySide6.QtCore import Qt

from gui.desktop_pet.characters.character_manager import CharacterManager
from gui.desktop_pet.customization import CharacterCustomizer

class CharacterCustomizerWidget(QWidget):
    def __init__(self, db_manager=None, pet_window=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.pet = pet_window
        self.char_mgr = CharacterManager(db_manager)
        self.customizer = CharacterCustomizer(db_manager)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("Multi-Character Companion & Customizer"))
        layout.addLayout(header)

        # Character Selector Dropdown
        char_row = QHBoxLayout()
        char_row.addWidget(QLabel("Select Active Companion:"))
        self.char_combo = QComboBox()
        for c in self.char_mgr.get_character_list():
            self.char_combo.addItem(f"{c['name']} ({c['species']})", c['id'])
        self.char_combo.currentIndexChanged.connect(self._on_character_changed)
        char_row.addWidget(self.char_combo)

        btn_switch = QPushButton("Switch Companion")
        btn_switch.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TitleBarMenuButton))
        btn_switch.clicked.connect(self._switch_companion)
        char_row.addWidget(btn_switch)

        layout.addLayout(char_row)

        # Customization Panel
        panel = QFrame()
        panel.setStyleSheet("background: rgba(124, 58, 237, 0.1); border: 1px solid #7C3AED; border-radius: 8px; padding: 12px;")
        panel_layout = QVBoxLayout(panel)

        name_row = QHBoxLayout()
        name_row.addWidget(QLabel("Companion Name:"))
        self.name_input = QLineEdit("code-Buddy")
        name_row.addWidget(self.name_input)
        panel_layout.addLayout(name_row)

        color_row = QHBoxLayout()
        color_row.addWidget(QLabel("Color Palette:"))
        self.color_combo = QComboBox()
        self.color_combo.addItems(["Purple (Default)", "Emerald Green", "Ocean Blue", "Neon Cyberpunk", "Sunset Orange", "Crimson Red"])
        color_row.addWidget(self.color_combo)
        panel_layout.addLayout(color_row)

        acc_row = QHBoxLayout()
        self.cb_hat = QCheckBox("Wear Hat / Crown")
        self.cb_hat.setChecked(True)
        acc_row.addWidget(self.cb_hat)

        self.cb_glasses = QCheckBox("Wear Glasses / Headphones")
        self.cb_glasses.setChecked(True)
        acc_row.addWidget(self.cb_glasses)

        panel_layout.addLayout(acc_row)

        speed_row = QHBoxLayout()
        speed_row.addWidget(QLabel("Walking Speed:"))
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(1, 3)
        self.speed_slider.setValue(1)
        speed_row.addWidget(self.speed_slider)
        panel_layout.addLayout(speed_row)

        btn_save = QPushButton("💾 Save Customization")
        btn_save.clicked.connect(self._save)
        panel_layout.addWidget(btn_save)

        layout.addWidget(panel)

        # Community Pack Actions
        pack_row = QHBoxLayout()
        btn_imp = QPushButton("📥 Import Character Pack")
        btn_imp.clicked.connect(self._import_pack)
        pack_row.addWidget(btn_imp)

        btn_exp = QPushButton("📤 Export Character Pack")
        btn_exp.clicked.connect(self._export_pack)
        pack_row.addWidget(btn_exp)

        layout.addLayout(pack_row)

    def _on_character_changed(self, idx: int):
        char_id = self.char_combo.currentData()
        active = [c for c in self.char_mgr.get_character_list() if c['id'] == char_id]
        if active:
            self.name_input.setText(active[0]['name'])

    def _switch_companion(self):
        char_id = self.char_combo.currentData()
        self.char_mgr.set_active_character(char_id)
        if self.pet:
            char_name = self.name_input.text()
            self.pet.say(f"Switched active companion to {char_name}!")
        QMessageBox.information(self, "Companion Switched", f"Active companion changed to {self.name_input.text()}!")

    def _save(self):
        char_id = self.char_combo.currentData()
        custom = {
            "name": self.name_input.text(),
            "color_palette": self.color_combo.currentText(),
            "accessories": {"hat": self.cb_hat.isChecked(), "glasses": self.cb_glasses.isChecked()},
            "walking_speed": self.speed_slider.value()
        }
        self.customizer.save_customization(char_id, custom)
        QMessageBox.information(self, "Customization Saved", "Character cosmetics and preferences saved successfully!")

    def _import_pack(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import Character Pack", "", "Zip Files (*.zip)")
        if path:
            res = self.customizer.import_pack(path)
            if "name" in res:
                QMessageBox.information(self, "Pack Imported", f"Successfully imported character pack for {res['name']}!")
            else:
                QMessageBox.warning(self, "Import Failed", "Failed to import pack.")

    def _export_pack(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export Character Pack", "character_pack.zip", "Zip Files (*.zip)")
        if path:
            char_data = {"name": self.name_input.text(), "color": self.color_combo.currentText()}
            if self.customizer.export_pack(path, char_data):
                QMessageBox.information(self, "Pack Exported", f"Saved pack to {path}")
