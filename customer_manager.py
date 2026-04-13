import os
from PyQt6 import QtWidgets, uic
import database
from customer_profile import CustomerProfileWindow


class BookingHistoryWindow(QtWidgets.QDialog):
    def __init__(self, customer, parent=None):
        super().__init__(parent)

        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "booking_history.ui")
        uic.loadUi(ui_path, self)

        self.setWindowTitle(f"Booking History — {customer['name']}")
        self.lblHeaderTitle.setText(f"📋 Booking History for: {customer['name']}")
        self.btnClose.clicked.connect(self.accept)
        self.load_history(customer['id'])

    def load_history(self, customer_id):
        records = database.fetch_customer_bookings(customer_id)
        self.tableBookings.setRowCount(len(records))
        self.tableBookings.horizontalHeader().setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeMode.Stretch
        )

        for i, r in enumerate(records):
            self.tableBookings.setItem(i, 0, QtWidgets.QTableWidgetItem(str(r['ticket_id'])))
            self.tableBookings.setItem(i, 1, QtWidgets.QTableWidgetItem(r['movie_title']))
            self.tableBookings.setItem(i, 2, QtWidgets.QTableWidgetItem(str(r['show_time'])))
            self.tableBookings.setItem(i, 3, QtWidgets.QTableWidgetItem(r['seat_number']))
            self.tableBookings.setItem(i, 4, QtWidgets.QTableWidgetItem(f"₱{r['price']}"))
            booked_at = r.get('booked_at') or r.get('created_at', '')
            self.tableBookings.setItem(i, 5, QtWidgets.QTableWidgetItem(str(booked_at)))


class CustomerManagerWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "customer_manager.ui")
        uic.loadUi(ui_path, self)

        self.setWindowTitle("CineStream | Customer Manager")
        self.selected_customer_id = None

        # Connections
        self.btnSave.clicked.connect(self.save_customer)
        self.btnClear.clicked.connect(self.clear_form)
        self.btnDelete.clicked.connect(self.delete_customer)
        self.btnViewHistory.clicked.connect(self.view_history)
        self.tableCustomers.cellClicked.connect(self.load_customer_to_form)

        self.load_customers()

    def load_customers(self):
        customers = database.fetch_all_customers()
        self.tableCustomers.setRowCount(len(customers))
        for i, c in enumerate(customers):
            self.tableCustomers.setItem(i, 0, QtWidgets.QTableWidgetItem(str(c['id'])))
            self.tableCustomers.setItem(i, 1, QtWidgets.QTableWidgetItem(c['name']))
            self.tableCustomers.setItem(i, 2, QtWidgets.QTableWidgetItem(c['contact'] or ''))
            self.tableCustomers.setItem(i, 3, QtWidgets.QTableWidgetItem(c['email'] or ''))  # ← email added
            self.tableCustomers.setItem(i, 4, QtWidgets.QTableWidgetItem('Yes' if c['is_senior'] else 'No'))
            self.tableCustomers.setItem(i, 5, QtWidgets.QTableWidgetItem('Yes' if c['is_pwd'] else 'No'))
        self.tableCustomers.horizontalHeader().setStretchLastSection(True)

    def load_customer_to_form(self, row):
        self.selected_customer_id = int(self.tableCustomers.item(row, 0).text())
        self.txtName.setText(self.tableCustomers.item(row, 1).text())
        self.txtContact.setText(self.tableCustomers.item(row, 2).text())
        self.txtEmail.setText(self.tableCustomers.item(row, 3).text())  # ← email populated
        self.chkSenior.setChecked(self.tableCustomers.item(row, 4).text() == 'Yes')
        self.chkPWD.setChecked(self.tableCustomers.item(row, 5).text() == 'Yes')
        self.lblStatus.setText(f"✏️ Editing Customer ID: {self.selected_customer_id}")
        self.lblStatus.setStyleSheet("color: #C8860A; font-family: 'Courier New';")

    def save_customer(self):
        name = self.txtName.text().strip()
        contact = self.txtContact.text().strip()
        email = self.txtEmail.text().strip()
        is_senior = 1 if self.chkSenior.isChecked() else 0
        is_pwd = 1 if self.chkPWD.isChecked() else 0

        if not name:
            self.lblStatus.setText("❌ Name is required!")
            self.lblStatus.setStyleSheet("color: #E05A5A; font-family: 'Courier New';")
            return

        if self.selected_customer_id:
            success = database.update_customer(self.selected_customer_id, name, contact, email, is_senior, is_pwd)
            msg = "✅ Customer updated!" if success else "❌ Failed to update."
        else:
            success = database.insert_customer(name, contact, email, is_senior, is_pwd)
            msg = "✅ Customer added!" if success else "❌ Failed to add."

        self.lblStatus.setText(msg)
        self.lblStatus.setStyleSheet(
            "color: #27ae60; font-family: 'Courier New';" if success
            else "color: #E05A5A; font-family: 'Courier New';"
        )
        if success:
            self.load_customers()
            self.clear_form()

    def delete_customer(self):
        if not self.selected_customer_id:
            self.lblStatus.setText("❌ Select a customer first!")
            self.lblStatus.setStyleSheet("color: #E05A5A; font-family: 'Courier New';")
            return

        confirm = QtWidgets.QMessageBox.question(
            self, "Confirm Delete",
            f"Delete customer ID {self.selected_customer_id}?"
        )
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            success = database.delete_customer(self.selected_customer_id)
            if success:
                self.lblStatus.setText("✅ Customer deleted.")
                self.lblStatus.setStyleSheet("color: #27ae60; font-family: 'Courier New';")
                self.load_customers()
                self.clear_form()
            else:
                self.lblStatus.setText("❌ Failed to delete customer.")
                self.lblStatus.setStyleSheet("color: #E05A5A; font-family: 'Courier New';")

    def view_profile(self):
        if not self.selected_customer_id:
            self.lblStatus.setText("❌ Select a customer first!")
            self.lblStatus.setStyleSheet("color: #E05A5A; font-family: 'Courier New';")
            return
        customer = {'id': self.selected_customer_id, 'name': self.txtName.text()}
        self.profile_window = CustomerProfileWindow(customer)
        self.profile_window.show()

    def view_history(self):
        if not self.selected_customer_id:
            self.lblStatus.setText("❌ Select a customer first!")
            self.lblStatus.setStyleSheet("color: #E05A5A; font-family: 'Courier New';")
            return
        customer = {
            'id': self.selected_customer_id,
            'name': self.txtName.text()
        }
        self.history_window = BookingHistoryWindow(customer, parent=self)
        self.history_window.exec()

    def clear_form(self):
        self.selected_customer_id = None
        self.txtName.clear()
        self.txtContact.clear()
        self.txtEmail.clear()
        self.chkSenior.setChecked(False)
        self.chkPWD.setChecked(False)
        self.lblStatus.setText("")