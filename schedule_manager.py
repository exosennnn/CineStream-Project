import os
from PyQt6 import QtWidgets, uic, QtCore
import database

class ScheduleManagerWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "schedule_manager.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Schedule Manager")
        self.selected_id = None

        self.load_movies()
        self.load_halls()

        self.dtShowTime.setDateTime(QtCore.QDateTime.currentDateTime())

        self.btnSave.clicked.connect(self.save_schedule)
        self.btnClear.clicked.connect(self.clear_form)
        self.btnDelete.clicked.connect(self.delete_schedule)
        self.tableSchedules.cellClicked.connect(self.load_to_form)

        self.load_schedules()

    def load_movies(self):
        movies = database.fetch_all_movies_full()
        self.cmbMovie.clear()
        for m in movies:
            self.cmbMovie.addItem(m['title'], m['id'])

    def load_halls(self):
        halls = database.fetch_all_halls()
        self.cmbHall.clear()
        for h in halls:
            self.cmbHall.addItem(h['name'], h['id'])

    def load_schedules(self):
        schedules = database.fetch_all_schedules()
        self.tableSchedules.setRowCount(len(schedules))
        for i, s in enumerate(schedules):
            self.tableSchedules.setItem(i, 0, QtWidgets.QTableWidgetItem(str(s['id'])))
            self.tableSchedules.setItem(i, 1, QtWidgets.QTableWidgetItem(s['title']))
            self.tableSchedules.setItem(i, 2, QtWidgets.QTableWidgetItem(str(s['show_time'])))
            self.tableSchedules.setItem(i, 3, QtWidgets.QTableWidgetItem(s.get('hall_name', 'Hall 1')))
        self.tableSchedules.horizontalHeader().setStretchLastSection(True)

    def load_to_form(self, row):
        self.selected_id = int(self.tableSchedules.item(row, 0).text())
        movie_title = self.tableSchedules.item(row, 1).text()
        show_time_str = self.tableSchedules.item(row, 2).text()
        hall_name = self.tableSchedules.item(row, 3).text()

        # Find movie ID from title
        for i in range(self.cmbMovie.count()):
            if self.cmbMovie.itemText(i) == movie_title:
                self.cmbMovie.setCurrentIndex(i)
                break
        self.dtShowTime.setDateTime(QtCore.QDateTime.fromString(show_time_str, "yyyy-MM-dd HH:mm:ss"))

        # Find hall ID from name
        for i in range(self.cmbHall.count()):
            if self.cmbHall.itemText(i) == hall_name:
                self.cmbHall.setCurrentIndex(i)
                break

        self.lblStatus.setText(f"✏️ Editing schedule ID: {self.selected_id}")
        self.lblStatus.setStyleSheet("color: blue;")

    def save_schedule(self):
        movie_id = self.cmbMovie.currentData()
        if not movie_id:
            self.lblStatus.setText("❌ Select a movie!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        show_time = self.dtShowTime.dateTime().toString("yyyy-MM-dd HH:mm:ss")
        hall_id = self.cmbHall.currentData()
        if not hall_id:
            self.lblStatus.setText("❌ Select a hall!")
            self.lblStatus.setStyleSheet("color: red;")
            return

        if self.selected_id:
            success = database.update_schedule(self.selected_id, movie_id, show_time, hall_id)
            msg = "✅ Schedule updated!" if success else "❌ Failed to update."
        else:
            success = database.insert_schedule(movie_id, show_time, hall_id)
            msg = "✅ Schedule added!" if success else "❌ Failed to add."

        self.lblStatus.setText(msg)
        self.lblStatus.setStyleSheet("color: green;" if success else "color: red;")
        if success:
            self.load_schedules()
            self.clear_form()

    def delete_schedule(self):
        if not self.selected_id:
            self.lblStatus.setText("❌ Select a schedule first!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        confirm = QtWidgets.QMessageBox.question(
            self, "Confirm Delete",
            f"Delete schedule ID {self.selected_id}?\nAll bookings for this schedule will also be deleted.",
            QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No
        )
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            success = database.delete_schedule(self.selected_id)
            if success:
                self.load_schedules()
                self.clear_form()
                self.lblStatus.setText("✅ Schedule deleted.")
                self.lblStatus.setStyleSheet("color: green;")
            else:
                self.lblStatus.setText("❌ Failed to delete.")
                self.lblStatus.setStyleSheet("color: red;")

    def clear_form(self):
        self.selected_id = None
        self.cmbMovie.setCurrentIndex(0)
        self.dtShowTime.setDateTime(QtCore.QDateTime.currentDateTime())
        if self.cmbHall.count() > 0:
            self.cmbHall.setCurrentIndex(0)
        self.lblStatus.setText("")