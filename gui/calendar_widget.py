"""
Productivity Calendar Widget for code-Buddy Dashboard.
Displays daily agenda, upcoming deadlines, event creation dialog, countdown timers, and color categories.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QCalendarWidget, QDialog, QFormLayout,
    QComboBox, QTimeEdit, QMessageBox, QSplitter, QStyle
)
from PySide6.QtCore import Qt, QDate, QTime, QDateTime
from productivity.calendar.calendar_manager import CalendarManager

class CalendarWidget(QWidget):
    def __init__(self, db_manager=None, pet_window=None, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.pet = pet_window
        self.manager = CalendarManager(db_manager, pet_window)
        self._init_ui()
        self.refresh_events()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("Productivity Calendar & Daily Agenda"))

        btn_add = QPushButton("Add Event")
        btn_add.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogNewFolder))
        btn_add.clicked.connect(self._open_add_dialog)
        header.addWidget(btn_add)

        btn_check = QPushButton("Check Reminders")
        btn_check.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation))
        btn_check.clicked.connect(self._check_reminders)
        header.addWidget(btn_check)

        layout.addLayout(header)

        # Splitter: Left = Qt Calendar, Right = Event List
        splitter = QSplitter(Qt.Horizontal)

        self.calendar = QCalendarWidget()
        self.calendar.setStyleSheet("background: #1E1B2E; color: #FFFFFF;")
        self.calendar.selectionChanged.connect(self.refresh_events)
        splitter.addWidget(self.calendar)

        self.event_list = QListWidget()
        splitter.addWidget(self.event_list)

        splitter.setSizes([380, 420])
        layout.addWidget(splitter)

    def refresh_events(self):
        self.event_list.clear()
        selected_date = self.calendar.selectedDate().toString(Qt.ISODate)
        events = self.manager.get_events()

        found = False
        for ev in events:
            if ev.start_time.startswith(selected_date):
                found = True
                text = f"{ev.title} ({ev.start_time[11:16]})\n   Category: {ev.category} | Location: {ev.location or 'N/A'}"
                item = QListWidgetItem(text)
                self.event_list.addItem(item)

        if not found:
            self.event_list.addItem(f"No events scheduled for {selected_date}.")

    def _open_add_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Add New Event")
        form = QFormLayout(dlg)

        title_in = QLineEdit()
        cat_in = QComboBox()
        cat_in.addItems(["Study", "Meeting", "Deadline", "Task", "Birthday", "Personal"])
        desc_in = QLineEdit()
        time_in = QTimeEdit(QTime.currentTime())

        form.addRow("Event Title:", title_in)
        form.addRow("Category:", cat_in)
        form.addRow("Description:", desc_in)
        form.addRow("Start Time:", time_in)

        btn_save = QPushButton("Save Event")
        btn_save.clicked.connect(lambda: self._save_event(dlg, title_in.text(), cat_in.currentText(), desc_in.text(), time_in.time()))
        form.addRow(btn_save)

        dlg.exec()

    def _save_event(self, dlg: QDialog, title: str, category: str, desc: str, time_obj: QTime):
        if not title:
            QMessageBox.warning(dlg, "Error", "Event title required.")
            return

        selected_qdate = self.calendar.selectedDate()
        dt_str = QDateTime(selected_qdate, time_obj).toString(Qt.ISODate)

        self.manager.add_event(
            title=title,
            start_time=dt_str,
            end_time=dt_str,
            category=category,
            description=desc
        )
        dlg.accept()
        self.refresh_events()

    def _check_reminders(self):
        msg = self.manager.check_proactive_reminders()
        if msg:
            QMessageBox.information(self, "Active Reminder", msg)
        else:
            QMessageBox.information(self, "Reminders", "No immediate upcoming event reminders.")
