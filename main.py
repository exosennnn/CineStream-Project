import sys
import os
from PyQt6 import QtWidgets, uic, QtGui, QtCore
import database
from movie_manager import MovieManagerWindow
from schedule_manager import ScheduleManagerWindow
from customer_manager import CustomerManagerWindow
from sales_report import SalesReportWindow
from qr_ticket import print_tickets_for_booking
from audit_log import AuditLogWindow
from themes import LIGHT_THEME, DARK_THEME, DARK_CINEMA_THEME
from seat_map import SeatMapWindow
from promo_manager import PromoManagerWindow
from now_showing import NowShowingWindow
from hall_manager import HallManagerWindow
from admin_reports import AdminReportsWindow
from pricing_manager import PricingManagerWindow

class CineStreamApp(QtWidgets.QMainWindow):
    def __init__(self, user):
        super().__init__()

        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "main_window.ui")

        if not os.path.exists(ui_path):
            QtWidgets.QMessageBox.critical(self, "Error", f"UI file not found: {ui_path}")
            return

        uic.loadUi(ui_path, self)

        # --- Set minimum size to prevent layout from becoming unreadable ---
        self.setMinimumSize(1000, 700)

        self.setWindowTitle("CineStream | Theater & Ticket Manager")
        self.schedules = []
        self.current_user = user

        # --- SHOW LOGGED IN USER WITH ROLE BADGE ---
        username = user.get('username', 'Unknown')
        role = user.get('role', 'user').capitalize()

        if hasattr(self, 'lblLoggedIn'):
            self.lblLoggedIn.setText(f"Logged in as: {username}")

        if hasattr(self, 'lblRoleBadge'):
            self.lblRoleBadge.setText(role.upper())
            if role.lower() != 'admin':
                self.lblRoleBadge.setStyleSheet("""
                    color: #888880;
                    font-size: 9px;
                    font-family: 'Courier New', monospace;
                    font-weight: bold;
                    background-color: #2C2C2C;
                    padding: 2px 8px;
                    border-radius: 10px;
                """)

        # --- ROLE-BASED ACCESS ---
        if user.get('role') != 'admin':
            admin_buttons = [
                'btnDelete', 'btnManageMovies', 'btnManageSchedules',
                'btnManageCustomers', 'btnSalesReport', 'btnManagePromos',
                'btnManageHalls', 'btnAdminReports', 'btnPricing', 'btnAuditLog'
            ]
            for btn_name in admin_buttons:
                if hasattr(self, btn_name):
                    getattr(self, btn_name).setEnabled(False)
                    getattr(self, btn_name).setToolTip("Admin only")
            if hasattr(self, 'lblRoleBadge'):
                self.lblRoleBadge.hide()

        # --- CONNECT SIGNALS ---
        if hasattr(self, 'btnRefresh'):
            self.btnRefresh.clicked.connect(self.refresh_all)
        if hasattr(self, 'btnDelete'):
            self.btnDelete.clicked.connect(self.void_ticket)
        if hasattr(self, 'btnLogout'):
            self.btnLogout.clicked.connect(self.handle_logout)
        if hasattr(self, 'btnAuditLog'):
            self.btnAuditLog.clicked.connect(self.open_audit_log)
        if hasattr(self, 'cmbSchedule'):
            self.cmbSchedule.currentIndexChanged.connect(self.on_schedule_changed)
        if hasattr(self, 'btnLookupCustomer'):
            self.btnLookupCustomer.clicked.connect(self.lookup_customer)
        if hasattr(self, 'btnOpenSeatMap'):
            self.btnOpenSeatMap.clicked.connect(self.open_seat_map)

        if user.get('role') == 'admin':
            if hasattr(self, 'btnManageMovies'):
                self.btnManageMovies.clicked.connect(self.open_movie_manager)
            if hasattr(self, 'btnManageSchedules'):
                self.btnManageSchedules.clicked.connect(self.open_schedule_manager)
            if hasattr(self, 'btnManageCustomers'):
                self.btnManageCustomers.clicked.connect(self.open_customer_manager)
            if hasattr(self, 'btnSalesReport'):
                self.btnSalesReport.clicked.connect(self.open_sales_report)
            if hasattr(self, 'btnManagePromos'):
                self.btnManagePromos.clicked.connect(self.open_promo_manager)
            if hasattr(self, 'btnManageHalls'):
                self.btnManageHalls.clicked.connect(self.open_hall_manager)
            if hasattr(self, 'btnAdminReports'):
                self.btnAdminReports.clicked.connect(self.open_admin_reports)
            if hasattr(self, 'btnPricing'):
                self.btnPricing.clicked.connect(self.open_pricing_manager)
        if hasattr(self, 'btnNowShowing'):
            self.btnNowShowing.clicked.connect(self.open_now_showing)

        # --- APPLY DARK THEME (matches login page) ---
        app = QtWidgets.QApplication.instance()
        app.setStyleSheet(DARK_THEME)

        # --- INITIAL LOAD ---
        self.load_schedules()
        self.load_ticket_manager()
        self.load_booked_seats()

        # --- FADE-IN ANIMATION ---
        self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
        if hasattr(self, 'centralwidget'):
            self.centralwidget.setGraphicsEffect(self._opacity_effect)
            self._fade_anim = QtCore.QPropertyAnimation(self._opacity_effect, b"opacity")
            self._fade_anim.setDuration(600)
            self._fade_anim.setStartValue(0.0)
            self._fade_anim.setEndValue(1.0)
            self._fade_anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
            self._fade_anim.start()

    # --- SEAT MAP WINDOW ---
    def open_seat_map(self):
        schedule_id = self.get_selected_schedule_id()
        idx = self.cmbSchedule.currentIndex()
        # Retrieve stored hall name from item data
        hall_name = self.cmbSchedule.itemData(idx, QtCore.Qt.ItemDataRole.UserRole) or 'Hall 1'
        schedule_label = self.cmbSchedule.currentText() if hasattr(self, 'cmbSchedule') else ""
        if not schedule_label:
            QtWidgets.QMessageBox.warning(self, "No Schedule", "Please select a schedule first!")
            return
        show_time = None
        if self.schedules and hasattr(self, 'cmbSchedule') and self.cmbSchedule.currentIndex() >= 0:
            show_time = self.schedules[self.cmbSchedule.currentIndex()].get('show_time')
        seat_map = SeatMapWindow(schedule_id, schedule_label, show_time=show_time, hall_name=hall_name, user_id=None, user_email=None, parent=self)
        seat_map.booking_confirmed.connect(self.on_booking_confirmed)
        seat_map.exec()

    def on_booking_confirmed(self, customer, seats, total):
        database.log_action(
            self.current_user['id'],
            self.current_user['username'],
            "BOOK_SEATS",
            f"{len(seats)} seat(s) booked for {customer} | Total: ₱{total:.2f}"
        )
        self.refresh_all()

    # --- ADMIN WINDOWS ---
    def open_movie_manager(self):
        self.movie_manager = MovieManagerWindow()
        self.movie_manager.show()

    def open_schedule_manager(self):
        self.schedule_manager = ScheduleManagerWindow()
        self.schedule_manager.show()
        self.schedule_manager.destroyed.connect(self.refresh_all)
        self.schedule_manager.destroyed.connect(self.load_schedules)

    def open_customer_manager(self):
        self.customer_manager = CustomerManagerWindow()
        self.customer_manager.show()

    def open_admin_reports(self):
        self.admin_reports = AdminReportsWindow(self.current_user)
        self.admin_reports.show()

    def open_hall_manager(self):
        self.hall_manager = HallManagerWindow()
        self.hall_manager.show()

    def open_pricing_manager(self):
        self.pricing_manager = PricingManagerWindow()
        self.pricing_manager.show()

    def open_now_showing(self):
        self.now_showing = NowShowingWindow(self)
        self.now_showing.show()

    def open_promo_manager(self):
        self.promo_manager = PromoManagerWindow()
        self.promo_manager.show()

    def open_sales_report(self):
        self.sales_report = SalesReportWindow()
        self.sales_report.show()

    def open_audit_log(self):
        self.audit_log_window = AuditLogWindow()
        self.audit_log_window.show()

    # --- LOGOUT ---
    def handle_logout(self):
        confirm = QtWidgets.QMessageBox(
            QtWidgets.QMessageBox.Icon.Question,
            "Logout",
            "Are you sure you want to logout?",
            QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No,
            self
        )
        confirm.setDefaultButton(QtWidgets.QMessageBox.StandardButton.No)
        confirm.setStyleSheet("""
            QMessageBox {
                background-color: #0D0D0D;
                color: #F5F0E8;
            }
            QMessageBox QLabel {
                color: #F5F0E8;
            }
            QPushButton {
                background-color: #1E1E1E;
                color: #F5F0E8;
                border: 1px solid #C8860A;
                border-radius: 4px;
                padding: 5px 12px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #C8860A;
                color: #0D0D0D;
            }
        """)
        if confirm.exec() == QtWidgets.QMessageBox.StandardButton.Yes:
            app = QtWidgets.QApplication.instance()
            app.setStyleSheet(DARK_CINEMA_THEME)
            from login import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()

    # --- SCHEDULE DROPDOWN ---
    def load_schedules(self):
        self.schedules = database.fetch_schedules()
        if hasattr(self, 'cmbSchedule'):
            self.cmbSchedule.clear()
            for s in self.schedules:
                label = f"{s['title']} | {s['show_time']}"
                if s.get('hall_name'):
                    label += f" | {s['hall_name']}"
                self.cmbSchedule.addItem(label)
                # Store hall name in item data
                self.cmbSchedule.setItemData(self.cmbSchedule.count()-1, s.get('hall_name', 'Hall 1'), QtCore.Qt.ItemDataRole.UserRole)

    def get_selected_schedule_id(self):
        if hasattr(self, 'cmbSchedule') and self.cmbSchedule.currentIndex() >= 0 and self.schedules:
            return self.schedules[self.cmbSchedule.currentIndex()]['id']
        return 1

    def on_schedule_changed(self):
        self.load_booked_seats()
        self.load_ticket_manager()

    def load_booked_seats(self):
        schedule_id = self.get_selected_schedule_id()
        booked = database.get_booked_seats(schedule_id)
        total = 50  # could be fetched from hall table
        available = total - len(booked)
        if hasattr(self, 'lblSeatCount'):
            self.lblSeatCount.setText(f"🎬 SEATS: {available}/{total}")

    # --- CUSTOMER LOOKUP ---
    def lookup_customer(self):
        if not hasattr(self, 'txtCustomerName'):
            return

        name = self.txtCustomerName.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, "Input Error", "Enter a customer name to lookup!")
            return
        results = database.fetch_customer_by_name(name)
        if not results:
            QtWidgets.QMessageBox.information(self, "Not Found", "No customer found.")
            return
        if len(results) == 1:
            c = results[0]
            self.txtCustomerName.setText(c['name'])
            if hasattr(self, 'chkSenior'):
                self.chkSenior.setChecked(bool(c.get('is_senior', False)))
            if hasattr(self, 'chkPWD'):
                self.chkPWD.setChecked(bool(c.get('is_pwd', False)))
        else:
            names = [c['name'] for c in results]
            chosen, ok = QtWidgets.QInputDialog.getItem(self, "Select Customer", "Multiple found:", names, 0, False)
            if ok:
                c = next(x for x in results if x['name'] == chosen)
                self.txtCustomerName.setText(c['name'])
                if hasattr(self, 'chkSenior'):
                    self.chkSenior.setChecked(bool(c.get('is_senior', False)))
                if hasattr(self, 'chkPWD'):
                    self.chkPWD.setChecked(bool(c.get('is_pwd', False)))

    # --- TICKET MANAGER ---
    def load_ticket_manager(self):
        if not hasattr(self, 'tableTickets'):
            return

        records = database.fetch_all_tickets()
        self.tableTickets.setRowCount(len(records))

        for row_idx, data in enumerate(records):
            t_id = str(data['ticket_id']) if data['ticket_id'] else "---"
            movie = data['movie_title']
            seat = data['seat_number'] if data['seat_number'] else "AVAILABLE"
            cust = data['customer_name'] if data['customer_name'] else "NO BOOKING"
            price = f"₱{data['price']}" if data['price'] else "0.00"

            self.tableTickets.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(t_id))
            self.tableTickets.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(movie))

            seat_item = QtWidgets.QTableWidgetItem(seat)
            if data['ticket_id']:
                seat_item.setForeground(QtGui.QColor("#e74c3c"))
            else:
                seat_item.setForeground(QtGui.QColor("#27ae60"))

            self.tableTickets.setItem(row_idx, 2, seat_item)
            self.tableTickets.setItem(row_idx, 3, QtWidgets.QTableWidgetItem(cust))
            self.tableTickets.setItem(row_idx, 4, QtWidgets.QTableWidgetItem(price))

        # Set column resize modes
        header = self.tableTickets.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.Stretch)
        for i in range(5):
            if i != 1:
                header.setSectionResizeMode(i, QtWidgets.QHeaderView.ResizeMode.Interactive)

    def refresh_all(self):
        self.load_ticket_manager()
        self.load_booked_seats()

    def void_ticket(self):
        if not hasattr(self, 'tableTickets'):
            return

        current_row = self.tableTickets.currentRow()
        if current_row < 0:
            QtWidgets.QMessageBox.warning(self, "Error", "Select a row first!")
            return

        t_id_str = self.tableTickets.item(current_row, 0).text()
        if t_id_str == "---":
            QtWidgets.QMessageBox.warning(self, "Error", "This seat has no booking to void!")
            return

        confirm = QtWidgets.QMessageBox.question(
            self, "Confirm Void",
            f"Are you sure you want to void ticket #{t_id_str}?",
            QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No,
            QtWidgets.QMessageBox.StandardButton.No
        )

        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            if database.delete_ticket(t_id_str):
                database.log_action(
                    self.current_user['id'],
                    self.current_user['username'],
                    "VOID_TICKET",
                    f"Ticket #{t_id_str} voided"
                )
                self.refresh_all()
                QtWidgets.QMessageBox.information(self, "Success", "Ticket voided successfully!")
            else:
                QtWidgets.QMessageBox.warning(self, "Error", "Failed to void ticket!")


# --- EXECUTION ---
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    test_user = {'id': 1, 'username': 'admin', 'role': 'admin'}
    window = CineStreamApp(test_user)
    window.show()
    sys.exit(app.exec())