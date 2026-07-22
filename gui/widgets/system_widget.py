"""
System Resource Monitor Widget for code-Buddy.
Displays CPU, RAM, Disk, and Network stats using psutil.
"""
import psutil
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QFrame
from PySide6.QtCore import QTimer, Qt

class SystemMonitorWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("GlassPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        title = QLabel("💻 System Performance", self)
        title.setStyleSheet("font-weight: bold; color: #A78BFA; font-size: 13px;")
        layout.addWidget(title)

        # CPU Row
        self.cpu_bar, self.cpu_val = self._create_resource_row(layout, "CPU:")
        # RAM Row
        self.ram_bar, self.ram_val = self._create_resource_row(layout, "RAM:")
        # Disk Row
        self.disk_bar, self.disk_val = self._create_resource_row(layout, "Disk:")

        # Refresh Timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_stats)
        self.timer.start(2000)
        self.refresh_stats()

    def _create_resource_row(self, layout, label_text):
        row = QHBoxLayout()
        label = QLabel(label_text, self)
        label.setFixedWidth(40)
        label.setStyleSheet("color: #9CA3AF; font-size: 11px;")
        row.addWidget(label)

        bar = QProgressBar(self)
        bar.setFixedHeight(12)
        bar.setTextVisible(False)
        bar.setStyleSheet("""
            QProgressBar {
                background-color: #1A1D2B;
                border-radius: 6px;
                border: 1px solid rgba(255, 255, 255, 0.05);
            }
            QProgressBar::chunk {
                background-color: #7C3AED;
                border-radius: 5px;
            }
        """)
        row.addWidget(bar)

        val_label = QLabel("0%", self)
        val_label.setFixedWidth(45)
        val_label.setStyleSheet("font-weight: bold; font-size: 11px;")
        row.addWidget(val_label)

        layout.addLayout(row)
        return bar, val_label

    def refresh_stats(self):
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage('/').percent

        self.cpu_bar.setValue(int(cpu))
        self.cpu_val.setText(f"{cpu:.0f}%")

        self.ram_bar.setValue(int(ram))
        self.ram_val.setText(f"{ram:.0f}%")

        self.disk_bar.setValue(int(disk))
        self.disk_val.setText(f"{disk:.0f}%")
