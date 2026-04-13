import os
from PyQt6 import QtWidgets, uic
import database

# Default seat layout template per category row.
# Each tuple: (row_letter, category)
# Adjust this to match your preferred layout for any new hall.
DEFAULT_ROW_LAYOUT = [
    ('A', 'premiere'),
    ('B', 'regular'),
    ('C', 'regular'),
    ('D', 'couple'),
    ('E', 'accessible'),
]

# How many seats per row (left half + right half split by aisle)
SEATS_PER_ROW = 10


def generate_seat_layout(hall_name: str, capacity: int) -> bool:
    """
    Auto-generate seat_layout rows for a newly created hall.

    Strategy:
      - Use DEFAULT_ROW_LAYOUT rows (A–E) with SEATS_PER_ROW each = 50 seats base.
      - If capacity > 50, extra rows of 'regular' are appended (F, G, …).
      - If capacity < 50, rows are filled up to capacity then stop.
    Returns True on success, False on failure.
    """
    # Check if seats already exist for this hall (avoid duplicates on re-save)
    existing = database.fetch_seat_layout(hall_name)
    if existing:
        return True  # already has seats, skip

    seats_to_insert = []
    seats_added = 0

    # Build the row list — extend with extra 'regular' rows if capacity > 50
    row_layout = list(DEFAULT_ROW_LAYOUT)
    if capacity > len(DEFAULT_ROW_LAYOUT) * SEATS_PER_ROW:
        extra_count = (capacity - len(DEFAULT_ROW_LAYOUT) * SEATS_PER_ROW + SEATS_PER_ROW - 1) // SEATS_PER_ROW
        last_letter_ord = ord(DEFAULT_ROW_LAYOUT[-1][0])
        for i in range(extra_count):
            next_letter = chr(last_letter_ord + 1 + i)
            row_layout.append((next_letter, 'regular'))

    for row_letter, category in row_layout:
        for seat_num in range(1, SEATS_PER_ROW + 1):
            if seats_added >= capacity:
                break
            seats_to_insert.append((hall_name, f"{row_letter}{seat_num}", category, 0))
            seats_added += 1
        if seats_added >= capacity:
            break

    return database.insert_seat_layout_bulk(seats_to_insert)


class HallManagerWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "hall_manager.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Hall Manager")
        self.selected_id = None

        self.btnSave.clicked.connect(self.save_hall)
        self.btnClear.clicked.connect(self.clear_form)
        self.btnDelete.clicked.connect(self.delete_hall)
        self.tableHalls.cellClicked.connect(self.load_to_form)

        self.load_halls()

    def load_halls(self):
        halls = database.fetch_all_halls()
        self.tableHalls.setRowCount(len(halls))
        for i, h in enumerate(halls):
            self.tableHalls.setItem(i, 0, QtWidgets.QTableWidgetItem(str(h['id'])))
            self.tableHalls.setItem(i, 1, QtWidgets.QTableWidgetItem(h['name']))
            self.tableHalls.setItem(i, 2, QtWidgets.QTableWidgetItem(str(h['capacity'])))
            self.tableHalls.setItem(i, 3, QtWidgets.QTableWidgetItem(h['hall_type'].upper()))
            self.tableHalls.setItem(i, 4, QtWidgets.QTableWidgetItem('Yes' if h['is_active'] else 'No'))
        self.tableHalls.horizontalHeader().setStretchLastSection(True)

    def load_to_form(self, row):
        self.selected_id = int(self.tableHalls.item(row, 0).text())
        self.txtName.setText(self.tableHalls.item(row, 1).text())
        self.spinCapacity.setValue(int(self.tableHalls.item(row, 2).text()))
        self.cmbType.setCurrentText(self.tableHalls.item(row, 3).text().lower())
        self.chkActive.setChecked(self.tableHalls.item(row, 4).text() == 'Yes')
        self.lblStatus.setText(f"✏️ Editing Hall ID: {self.selected_id}")
        self.lblStatus.setStyleSheet("color: blue;")

    def save_hall(self):
        name = self.txtName.text().strip()
        if not name:
            self.lblStatus.setText("❌ Name is required!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        capacity  = self.spinCapacity.value()
        hall_type = self.cmbType.currentText()
        is_active = 1 if self.chkActive.isChecked() else 0

        if self.selected_id:
            # ── UPDATE existing hall ─────────────────────────────────────────────
            success = database.update_hall(self.selected_id, name, capacity, hall_type, is_active)
            if success:
                # Auto-generate seats if none exist yet (e.g. hall was renamed)
                seat_ok = generate_seat_layout(name, capacity)
                if not seat_ok:
                    self.lblStatus.setText("✅ Hall updated! ⚠️ Seat layout generation failed — check database.")
                    self.lblStatus.setStyleSheet("color: orange;")
                else:
                    self.lblStatus.setText("✅ Hall updated!")
                    self.lblStatus.setStyleSheet("color: green;")
            else:
                self.lblStatus.setText("❌ Failed to update.")
                self.lblStatus.setStyleSheet("color: red;")
        else:
            # ── INSERT new hall ──────────────────────────────────────────────────
            success = database.insert_hall(name, capacity, hall_type, is_active)
            if success:
                # Auto-generate seat layout immediately after hall creation
                seat_ok = generate_seat_layout(name, capacity)
                if seat_ok:
                    self.lblStatus.setText(
                        f"✅ Hall '{name}' added with {capacity} seats auto-generated!"
                    )
                    self.lblStatus.setStyleSheet("color: green;")
                else:
                    self.lblStatus.setText(
                        f"✅ Hall added! ⚠️ Seat layout generation failed — add seats manually."
                    )
                    self.lblStatus.setStyleSheet("color: orange;")
            else:
                self.lblStatus.setText("❌ Failed to add hall.")
                self.lblStatus.setStyleSheet("color: red;")

        if success:
            self.load_halls()
            self.clear_form()

    def delete_hall(self):
        if not self.selected_id:
            self.lblStatus.setText("❌ Select a hall first!")
            self.lblStatus.setStyleSheet("color: red;")
            return

        hall_name = self.txtName.text().strip()
        confirm = QtWidgets.QMessageBox.question(
            self, "Confirm Delete",
            f"Delete hall ID {self.selected_id}?\n\n"
            f"This will also remove all seat layout entries for '{hall_name}'."
        )
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            success = database.delete_hall(self.selected_id)
            if success:
                # Also clean up the seat_layout rows for this hall
                database.delete_seat_layout_for_hall(hall_name)
                self.load_halls()
                self.clear_form()
                self.lblStatus.setText("✅ Hall and its seat layout deleted.")
                self.lblStatus.setStyleSheet("color: green;")
            else:
                self.lblStatus.setText("❌ Cannot delete — hall has schedules.")
                self.lblStatus.setStyleSheet("color: red;")

    def clear_form(self):
        self.selected_id = None
        self.txtName.clear()
        self.spinCapacity.setValue(50)
        self.cmbType.setCurrentIndex(0)
        self.chkActive.setChecked(True)
        self.lblStatus.setText("")