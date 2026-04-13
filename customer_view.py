import os
import webbrowser
import warnings
from PyQt6 import QtWidgets, uic, QtCore, QtGui
import database
from seat_map import SeatMapWindow

warnings.filterwarnings("ignore", category=DeprecationWarning)

DARK_STYLE = """
    QDialog {
        background-color: #0D0D0D;
        border: 1px solid #C8860A;
    }
    QLabel {
        color: #F5F0E8;
        font-family: 'Courier New', monospace;
        font-size: 11px;
    }
    QLineEdit {
        background-color: #1E1E1E;
        color: #F5F0E8;
        border: 1px solid #333330;
        border-radius: 4px;
        padding: 8px 12px;
        font-family: 'Courier New', monospace;
        font-size: 11px;
    }
    QLineEdit:focus {
        border: 1px solid #C8860A;
    }
    QPushButton {
        background-color: #1E1E1E;
        color: #F5F0E8;
        border: 1px solid #C8860A;
        border-radius: 4px;
        padding: 6px 20px;
        font-family: 'Courier New', monospace;
        font-weight: bold;
        font-size: 11px;
    }
    QPushButton:hover {
        background-color: #C8860A;
        color: #0D0D0D;
    }
    QPushButton#btnCancel {
        border-color: #E05A5A;
        color: #E05A5A;
    }
    QPushButton#btnCancel:hover {
        background-color: #E05A5A;
        color: #0D0D0D;
    }
"""

LIST_STYLE = """
    QListWidget {
        background-color: #0D0D0D;
        border: 1px solid #333330;
        border-radius: 4px;
        outline: none;
    }
    QListWidget::item {
        background-color: #0D0D0D;
        color: #F5F0E8;
        padding: 8px;
        border-bottom: 1px solid #1E1E1E;
        font-family: 'Georgia', serif;
        font-size: 12px;
    }
    QListWidget::item:selected {
        background-color: #C8860A;
        color: #0D0D0D;
    }
    QListWidget::item:hover {
        background-color: #1E1E1E;
        color: #F5F0E8;
    }
"""

# Page indices in stackedWidget
PAGE_DASHBOARD = 0
PAGE_HISTORY   = 1
PAGE_DETAILS   = 2


class CustomerViewWindow(QtWidgets.QMainWindow):
    def __init__(self, user=None):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "customer_view.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Customer")
        self.user = user
        self._current_detail_movie = None  # track which movie is on the details page

        # ── 1. INITIAL STATE ──────────────────────────────────────────
        self.stackedWidget.setCurrentIndex(PAGE_DASHBOARD)

        # ── 2. UI TWEAKS ──────────────────────────────────────────────
        self.listNowShowing.setIconSize(QtCore.QSize(80, 120))
        self.listComingSoon.setIconSize(QtCore.QSize(80, 120))
        self.listNowShowing.setStyleSheet(LIST_STYLE)
        self.listComingSoon.setStyleSheet(LIST_STYLE)

        # Booking history table
        self.tableBookings.verticalHeader().setVisible(False)
        self.tableBookings.horizontalHeader().setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeMode.Stretch
        )

        if user:
            self.lblTitle.setText(f"CINESTREAM | Welcome, {user['username']}")
        else:
            self.lblTitle.setText("CINESTREAM | Guest")

        # ── 3. CONNECTIONS ────────────────────────────────────────────
        # Dashboard
        self.btnViewDetails.clicked.connect(self.view_selected_movie_details)
        self.btnMyBookings.clicked.connect(self.show_my_bookings)
        self.btnLogout.clicked.connect(self.logout)

        # Double-click a movie → go straight to details page
        self.listNowShowing.itemDoubleClicked.connect(self.on_movie_double_clicked)
        self.listComingSoon.itemDoubleClicked.connect(self.on_movie_double_clicked)

        # History page
        self.btnBackHistory.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(PAGE_DASHBOARD))

        # Details page
        self.btnDetailsBack.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(PAGE_DASHBOARD))
        self.btnDetailsBookNow.clicked.connect(self.book_from_details)
        self.btnWatchTrailer.clicked.connect(self.watch_trailer)

        self.load_movies()

    # ──────────────────────────────────────────────────────────────────
    #  THEMED DIALOGS
    # ──────────────────────────────────────────────────────────────────

    def _ask_email_dialog(self):
        """Fully themed email input dialog for guest bookings lookup."""
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("My Bookings")
        dialog.setFixedSize(440, 210)
        dialog.setStyleSheet(DARK_STYLE)

        layout = QtWidgets.QVBoxLayout(dialog)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)

        header = QtWidgets.QLabel("🎟️  MY BOOKINGS")
        header.setStyleSheet(
            "color: #C8860A; font-size: 13px; font-weight: bold; "
            "font-family: 'Courier New', monospace; letter-spacing: 2px;"
        )
        layout.addWidget(header)

        divider = QtWidgets.QFrame()
        divider.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        divider.setStyleSheet("background-color: #C8860A; max-height: 1px; border: none;")
        layout.addWidget(divider)

        lbl = QtWidgets.QLabel("ENTER YOUR EMAIL ADDRESS:")
        lbl.setStyleSheet("font-weight: bold; letter-spacing: 1px;")
        layout.addWidget(lbl)

        email_input = QtWidgets.QLineEdit()
        email_input.setPlaceholderText("e.g. customer@email.com")
        layout.addWidget(email_input)

        btn_row = QtWidgets.QHBoxLayout()
        btn_ok = QtWidgets.QPushButton("🔍  VIEW BOOKINGS")
        btn_cancel = QtWidgets.QPushButton("✖  CANCEL")
        btn_cancel.setObjectName("btnCancel")
        btn_row.addWidget(btn_ok)
        btn_row.addWidget(btn_cancel)
        layout.addLayout(btn_row)

        btn_ok.clicked.connect(dialog.accept)
        btn_cancel.clicked.connect(dialog.reject)
        email_input.returnPressed.connect(dialog.accept)

        accepted = dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted
        return email_input.text().strip(), accepted

    def _themed_info(self, title, message):
        """Themed info popup replacing QMessageBox.information."""
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setFixedSize(400, 160)
        dialog.setStyleSheet(DARK_STYLE)

        layout = QtWidgets.QVBoxLayout(dialog)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        lbl = QtWidgets.QLabel(message)
        lbl.setWordWrap(True)
        lbl.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl)

        btn_row = QtWidgets.QHBoxLayout()
        btn_ok = QtWidgets.QPushButton("OK")
        btn_ok.clicked.connect(dialog.accept)
        btn_row.addStretch()
        btn_row.addWidget(btn_ok)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        dialog.exec()

    # ──────────────────────────────────────────────────────────────────
    #  BOOKINGS / HISTORY
    # ──────────────────────────────────────────────────────────────────

    def show_my_bookings(self):
        bookings = []

        if self.user:
            bookings = database.fetch_bookings_by_user_id(self.user['id'])
        else:
            email, ok = self._ask_email_dialog()
            if ok and email:
                bookings = database.fetch_bookings_by_customer_email(email)
            else:
                return

        if not bookings:
            self._themed_info("My Bookings", "No bookings found.")
            return

        self.stackedWidget.setCurrentIndex(PAGE_HISTORY)
        self.load_history_table(bookings)

    def load_history_table(self, bookings):
        """Populate bookings table. Handles both dict rows and tuple rows."""
        self.tableBookings.setRowCount(0)

        for row_data in bookings:
            try:
                if hasattr(row_data, 'keys') or isinstance(row_data, dict):
                    t_id   = row_data.get('ticket_id') or row_data.get('id', '')
                    movie  = (row_data.get('movie_title') or row_data.get('movie', '')
                              or row_data.get('title', ''))
                    s_time = row_data.get('show_time') or row_data.get('showtime', '')
                    seat   = row_data.get('seat_number') or row_data.get('seat', '')
                    price  = (row_data.get('price') or row_data.get('total_price')
                              or row_data.get('amount', 0))
                    b_at   = (row_data.get('booked_at') or row_data.get('booking_date')
                              or row_data.get('created_at', ''))
                else:
                    t_id, movie, s_time, seat, price, b_at = row_data

                price = float(price) if price not in (None, '') else 0.0

            except (ValueError, TypeError, KeyError, IndexError) as e:
                print(f"[load_history_table] Skipping row: {e} | {row_data}")
                continue

            row_idx = self.tableBookings.rowCount()
            self.tableBookings.insertRow(row_idx)

            f_price  = f"₱{price:,.2f}"
            f_date   = s_time.strftime("%b %d, %Y") if hasattr(s_time, 'strftime') else str(s_time)
            f_booked = b_at.strftime("%b %d, %Y %H:%M") if hasattr(b_at, 'strftime') else str(b_at)

            for col, val in enumerate([str(t_id), str(movie), f_date, str(seat), f_price, f_booked]):
                item = QtWidgets.QTableWidgetItem(val)
                item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                self.tableBookings.setItem(row_idx, col, item)

    # ──────────────────────────────────────────────────────────────────
    #  MOVIES — LIST
    # ──────────────────────────────────────────────────────────────────

    def load_movies(self):
        movies = database.fetch_all_movies_full()
        self.listNowShowing.clear()
        self.listComingSoon.clear()

        for m in movies:
            title     = m['title']
            genre     = m.get('genre', '')
            duration  = m.get('duration') or 'N/A'
            item_text = f"{title}\n{genre} | {duration} min"

            item = QtWidgets.QListWidgetItem(item_text)
            item.setData(QtCore.Qt.ItemDataRole.UserRole, m)
            item.setForeground(QtGui.QColor("#F5F0E8"))

            poster_path = m.get('poster_path')
            if poster_path and os.path.exists(poster_path):
                pixmap = QtGui.QPixmap(poster_path)
                if not pixmap.isNull():
                    icon = QtGui.QIcon(
                        pixmap.scaled(80, 120,
                                      QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                                      QtCore.Qt.TransformationMode.SmoothTransformation)
                    )
                    item.setIcon(icon)
                else:
                    self._set_placeholder_icon(item)
            else:
                self._set_placeholder_icon(item)

            if m.get('status') == 'now_showing':
                self.listNowShowing.addItem(item)
            elif m.get('status') == 'coming_soon':
                self.listComingSoon.addItem(item)

    def _set_placeholder_icon(self, item):
        placeholder = QtGui.QPixmap(80, 120)
        placeholder.fill(QtGui.QColor("#1E1E1E"))
        item.setIcon(QtGui.QIcon(placeholder))

    def get_selected_movie(self):
        current_tab = self.tabWidget.currentWidget()
        if current_tab == self.tabNowShowing:
            current_item = self.listNowShowing.currentItem()
        else:
            current_item = self.listComingSoon.currentItem()
        return current_item.data(QtCore.Qt.ItemDataRole.UserRole) if current_item else None

    # ──────────────────────────────────────────────────────────────────
    #  MOVIE DETAILS PAGE
    # ──────────────────────────────────────────────────────────────────

    def on_movie_double_clicked(self, item):
        movie = item.data(QtCore.Qt.ItemDataRole.UserRole)
        self.show_movie_details(movie)

    def view_selected_movie_details(self):
        movie = self.get_selected_movie()
        if not movie:
            self._themed_info("No Selection", "Please select a movie first.")
            return
        self.show_movie_details(movie)

    def show_movie_details(self, movie):
        """Populate pageDetails widgets and switch to it."""
        self._current_detail_movie = movie

        # ── Poster ────────────────────────────────────────────────────
        poster_path = movie.get('poster_path')
        if poster_path and os.path.exists(poster_path):
            pixmap = QtGui.QPixmap(poster_path)
            if not pixmap.isNull():
                self.lblDetailsPoster.setPixmap(
                    pixmap.scaled(
                        160, 240,
                        QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                        QtCore.Qt.TransformationMode.SmoothTransformation
                    )
                )
            else:
                self._set_placeholder_poster()
        else:
            self._set_placeholder_poster()

        # ── Text fields ───────────────────────────────────────────────
        self.lblDetailsTitle.setText(movie.get('title', 'Unknown Title'))

        genre    = movie.get('genre', 'N/A')
        duration = movie.get('duration') or 'N/A'
        self.lblDetailsGenreDuration.setText(f"{genre}  ·  {duration} min")

        status = movie.get('status', '')
        if status == 'now_showing':
            self.lblDetailsStatus.setText('● NOW SHOWING')
            self.lblDetailsStatus.setStyleSheet(
                "color: #0D0D0D; background-color: #C8860A; font-size: 10px; "
                "font-weight: bold; font-family: 'Courier New', monospace; "
                "padding: 3px 10px; border-radius: 3px;"
            )
            self.btnDetailsBookNow.setEnabled(True)
        else:
            self.lblDetailsStatus.setText('◌ COMING SOON')
            self.lblDetailsStatus.setStyleSheet(
                "color: #C8860A; background-color: #1E1E1E; font-size: 10px; "
                "font-weight: bold; font-family: 'Courier New', monospace; "
                "padding: 3px 10px; border-radius: 3px; border: 1px solid #C8860A;"
            )
            self.btnDetailsBookNow.setEnabled(False)

        description = movie.get('description') or movie.get('synopsis') or 'No description available.'
        self.txtDetailsDescription.setPlainText(description)

        # ── Trailer ───────────────────────────────────────────────────
        trailer_url = movie.get('trailer_url', '')
        if trailer_url:
            self.lblDetailsTrailer.setText(f'<a href="{trailer_url}" style="color:#3498db;">▶ Watch Trailer Online</a>')
            self.btnWatchTrailer.setEnabled(True)
        else:
            self.lblDetailsTrailer.setText('')
            self.btnWatchTrailer.setEnabled(False)

        self.stackedWidget.setCurrentIndex(PAGE_DETAILS)

    def _set_placeholder_poster(self):
        placeholder = QtGui.QPixmap(160, 240)
        placeholder.fill(QtGui.QColor("#1E1E1E"))
        # Draw a small film-reel symbol in the centre
        painter = QtGui.QPainter(placeholder)
        painter.setPen(QtGui.QColor("#333330"))
        painter.setFont(QtGui.QFont("Courier New", 28))
        painter.drawText(placeholder.rect(), QtCore.Qt.AlignmentFlag.AlignCenter, "🎬")
        painter.end()
        self.lblDetailsPoster.setPixmap(placeholder)

    # ──────────────────────────────────────────────────────────────────
    #  BOOKING (triggered from details page)
    # ──────────────────────────────────────────────────────────────────

    def book_from_details(self):
        movie = self._current_detail_movie
        if not movie:
            return
        if movie.get('status') != 'now_showing':
            self._themed_info("Not Available", "This movie is not yet showing.")
            return
        self.choose_schedule(movie)

    def choose_schedule(self, movie):
        schedules = database.fetch_schedules_for_movie(movie['id'])
        if not schedules:
            self._themed_info("No Schedules", "No showtimes available for this movie.")
            return

        schedule_strs = [f"{s['show_time']} - {s['hall_name']}" for s in schedules]
        selected, ok = QtWidgets.QInputDialog.getItem(
            self, "Select Showtime", "Choose a showtime:",
            schedule_strs, 0, False
        )
        if ok and selected:
            idx = schedule_strs.index(selected)
            schedule = schedules[idx]
            self.open_seat_map(
                schedule['id'], movie['title'],
                schedule['show_time'], schedule['hall_name']
            )

    def open_seat_map(self, schedule_id, movie_title, show_time, hall_name):
        schedule_label = f"{movie_title} | {show_time}"
        user_id    = self.user['id'] if self.user else None
        user_email = self.user.get('email') if self.user else None

        seat_map = SeatMapWindow(
            schedule_id, schedule_label,
            show_time=show_time, hall_name=hall_name,
            user_id=user_id, user_email=user_email, parent=self
        )
        seat_map.booking_confirmed.connect(self.on_booking_confirmed)
        seat_map.exec()

    def on_booking_confirmed(self, customer, seats, total):
        self._themed_info(
            "Booking Confirmed",
            f"Thank you, {customer}!\nYour booking has been confirmed.\nTotal: ₱{total:.2f}"
        )

    # ──────────────────────────────────────────────────────────────────
    #  TRAILER
    # ──────────────────────────────────────────────────────────────────

    def watch_trailer(self):
        movie = self._current_detail_movie
        if not movie:
            return
        trailer_url = movie.get('trailer_url', '')
        if trailer_url:
            if not trailer_url.startswith(('http://', 'https://')):
                trailer_url = 'https://' + trailer_url
            webbrowser.open(trailer_url)
        else:
            self._themed_info("Trailer", "No trailer available for this movie.")

    # ──────────────────────────────────────────────────────────────────
    #  AUTH
    # ──────────────────────────────────────────────────────────────────

    def logout(self):
        self.close()
        from login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()