import os
from datetime import datetime
from PyQt6.QtWidgets import QDialog, QHeaderView, QTableWidgetItem, QAbstractItemView
from PyQt6.uic import loadUi
from PyQt6.QtCore import Qt

class BookingHistoryDialog(QDialog):
    def __init__(self, bookings, title="My Bookings", parent=None):
        super().__init__(parent)
        
        current_dir = os.path.dirname(os.path.abspath(__file__))
        ui_path = os.path.join(current_dir, "ui", "booking_history_dialog.ui")
        
        try:
            loadUi(ui_path, self)
        except Exception as e:
            print(f"Error: UI file not found at {ui_path}")
            raise e

        # Force the CineStream Dark Theme
        self.setStyleSheet("""
            QDialog { background-color: #0D0D0D; border: 2px solid #C8860A; }
            QLabel { color: #C8860A; font-family: 'Georgia'; font-size: 22px; font-weight: bold; }
            QTableWidget { 
                background-color: #141414; color: #F5F0E8; gridline-color: #333330; 
                border: 1px solid #333330; selection-background-color: #C8860A; 
                selection-color: #0D0D0D; font-family: 'Georgia';
            }
            QHeaderView::section { 
                background-color: #1a0a00; color: #C8860A; padding: 10px; 
                border: 1px solid #333330; font-weight: bold; 
            }
            QPushButton { 
                background-color: #1E1E1E; color: #F5F0E8; border: 1px solid #C8860A; 
                border-radius: 4px; padding: 8px 20px; font-family: 'Courier New'; font-weight: bold; 
            }
            QPushButton:hover { background-color: #C8860A; color: #0D0D0D; }
        """)

        self.tableBookings.verticalHeader().setVisible(False)
        self.tableBookings.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tableBookings.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        # Load the data
        self.load_user_bookings(bookings)
        self.btnClose.clicked.connect(self.accept)

    def load_user_bookings(self, db_results):
        self.tableBookings.setRowCount(0)
        
        if not db_results:
            return

        for row_data in db_results:
            # Check if data is a dictionary or a tuple/list
            if isinstance(row_data, dict):
                # If using DictCursor in MySQL
                t_id = row_data.get('ticket_id', 'N/A')
                movie = row_data.get('movie_title', row_data.get('movie', 'N/A'))
                s_time = row_data.get('show_time', 'N/A')
                seat = row_data.get('seat_number', row_data.get('seat', 'N/A'))
                price = row_data.get('price', 0)
                b_at = row_data.get('booked_at', 'N/A')
            else:
                # If using regular Tuple cursor, but with a safety check
                if len(row_data) < 5: continue # Skip incomplete rows
                t_id, movie, s_time, seat, price, *extra = row_data
                b_at = extra[0] if extra else "N/A"

            # Skip header row if "price" is a string
            try:
                f_price = f"₱{float(price):,.2f}"
            except (ValueError, TypeError):
                continue

            row_idx = self.tableBookings.rowCount()
            self.tableBookings.insertRow(row_idx)

            # Format Date
            f_date = s_time.strftime("%b %d, %Y - %I:%M %p") if hasattr(s_time, 'strftime') else str(s_time)
            
            display_list = [str(t_id), str(movie), f_date, str(seat), f_price, str(b_at)]

            for col, val in enumerate(display_list):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.tableBookings.setItem(row_idx, col, item)