import os
from PyQt6 import QtWidgets, QtCore, QtGui
import database
from qr_ticket import print_tickets_for_booking
from payment_dialog import PaymentDialog

CATEGORY_PRICES = {
    'premiere':   350.00,
    'regular':    250.00,
    'couple':     400.00,
    'accessible': 200.00,
}

CATEGORY_COLORS = {
    'premiere':   {'available': '#8e44ad', 'selected': '#f1c40f', 'booked': '#e74c3c', 'blocked': '#7f8c8d'},
    'regular':    {'available': '#2980b9', 'selected': '#f1c40f', 'booked': '#e74c3c', 'blocked': '#7f8c8d'},
    'couple':     {'available': '#e67e22', 'selected': '#f1c40f', 'booked': '#e74c3c', 'blocked': '#7f8c8d'},
    'accessible': {'available': '#27ae60', 'selected': '#f1c40f', 'booked': '#e74c3c', 'blocked': '#7f8c8d'},
}

MAX_SEATS_PER_BOOKING = 10

CINEMATIC_DARK_STYLE = """
QDialog {
    background-color: #0D0D0D;
}
QToolTip {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    font-family: 'Courier New', monospace;
    font-size: 10px;
}
QLabel {
    color: #F5F0E8;
    font-family: 'Courier New', monospace;
}
QLineEdit {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #333330;
    border-radius: 4px;
    padding: 5px;
    font-family: 'Courier New', monospace;
}
QLineEdit:focus {
    border: 1px solid #C8860A;
}
QCheckBox {
    color: #F5F0E8;
    font-family: 'Courier New', monospace;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 3px;
    border: 1px solid #C8860A;
    background-color: #1E1E1E;
}
QCheckBox::indicator:checked {
    background-color: #C8860A;
}
QPushButton {
    font-family: 'Courier New', monospace;
    border-radius: 4px;
}
QPushButton#btnConfirm {
    background-color: #27ae60;
    color: white;
    font-weight: bold;
    padding: 10px;
    font-size: 11pt;
}
QPushButton#btnConfirm:hover {
    background-color: #2ecc71;
}
QPushButton#btnCancel {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
}
QPushButton#btnCancel:hover {
    background-color: #C8860A;
    color: #0D0D0D;
}
QPushButton#btnClearCart {
    background-color: #1E1E1E;
    color: #E05A5A;
    border: 1px solid #E05A5A;
}
QPushButton#btnClearCart:hover {
    background-color: #E05A5A;
    color: #0D0D0D;
}
QScrollArea {
    background-color: #141414;
    border: none;
}
QScrollBar:vertical {
    background-color: #0D0D0D;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background-color: #C8860A;
    border-radius: 4px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover {
    background-color: #E0A020;
}
QScrollBar:horizontal {
    background-color: #0D0D0D;
    height: 8px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background-color: #C8860A;
    border-radius: 4px;
    min-width: 20px;
}
QScrollBar::handle:horizontal:hover {
    background-color: #E0A020;
}
"""

class SeatMapWindow(QtWidgets.QDialog):
    booking_confirmed = QtCore.pyqtSignal(str, list, float)

    def __init__(self, schedule_id, schedule_label, show_time=None, hall_name='Hall 1',
                 user_id=None, user_email=None, parent=None):
        super().__init__(parent)
        self.schedule_id = schedule_id
        self.schedule_label = schedule_label
        self.show_time = show_time
        self.hall_name = hall_name
        self.user_id = user_id
        self.user_email = user_email
        self.selected_seats = {}
        self.seat_buttons = {}
        self.linked_customer_id = None

        self.setWindowTitle(f"Seat Selection — {schedule_label}")
        self.setMinimumSize(1000, 700)
        self.setStyleSheet(CINEMATIC_DARK_STYLE)
        self.setup_ui()
        self.load_seats()

    def setup_ui(self):
        root_layout = QtWidgets.QHBoxLayout(self)
        root_layout.setSpacing(10)
        root_layout.setContentsMargins(15, 15, 15, 15)

        # LEFT PANEL
        left_frame = QtWidgets.QFrame()
        left_frame.setStyleSheet("""
            QFrame {
                background-color: #141414;
                border: 1px solid #C8860A;
                border-radius: 8px;
            }
        """)
        left_layout = QtWidgets.QVBoxLayout(left_frame)
        left_layout.setContentsMargins(10, 10, 10, 10)

        # Top bar
        top_frame = QtWidgets.QFrame()
        top_frame.setMinimumHeight(50)
        top_frame.setMaximumHeight(50)
        top_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a0a00, stop:0.4 #2c1a00, stop:0.7 #1a0000, stop:1 #0d0d0d);
                border-bottom: 2px solid #C8860A;
            }
        """)
        top_layout = QtWidgets.QHBoxLayout(top_frame)
        top_layout.setContentsMargins(10, 5, 10, 5)
        film_lbl = QtWidgets.QLabel("▐ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ▌")
        film_lbl.setStyleSheet("color: #C8860A; font-size: 8px; font-family: 'Courier New';")
        title_lbl = QtWidgets.QLabel(f"🎬 {self.schedule_label}")
        title_lbl.setStyleSheet("color: #F5F0E8; font-size: 14px; font-weight: bold; font-family: 'Courier New'; letter-spacing: 2px;")
        top_layout.addWidget(film_lbl)
        top_layout.addWidget(title_lbl, alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        top_layout.addStretch()
        top_layout.addWidget(film_lbl)
        left_layout.addWidget(top_frame)

        # Screen indicator
        screen_label = QtWidgets.QLabel("▬▬▬▬▬▬  S C R E E N  ▬▬▬▬▬▬")
        screen_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        screen_label.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #1a1a2e, stop:0.5 #bdc3c7, stop:1 #1a1a2e);
            color: #1a1a2e; font-size: 12pt; font-weight: bold;
            padding: 6px; border-radius: 4px; margin: 0px 40px;
        """)
        left_layout.addWidget(screen_label)

        # Legend
        legend_layout = QtWidgets.QHBoxLayout()
        legend_items = [
            ('Premiere ₱350', '#8e44ad'),
            ('Regular ₱250', '#2980b9'),
            ('Couple ₱400', '#e67e22'),
            ('Accessible ₱200', '#27ae60'),
            ('Selected', '#f1c40f'),
            ('Booked', '#e74c3c'),
        ]
        for label, color in legend_items:
            lbl = QtWidgets.QLabel(f"■ {label}")
            lbl.setStyleSheet(f"color: {color}; font-size: 8pt; font-weight: bold; margin: 0 3px; background: transparent;")
            legend_layout.addWidget(lbl)
        legend_layout.addStretch()
        left_layout.addLayout(legend_layout)

        # Seat grid scroll area
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        seat_widget = QtWidgets.QWidget()
        seat_widget.setStyleSheet("background-color: #0D0D0D;")
        self.seat_grid = QtWidgets.QGridLayout(seat_widget)
        self.seat_grid.setSpacing(5)
        scroll.setWidget(seat_widget)
        left_layout.addWidget(scroll)

        # Seat counter
        self.lblSeatCounter = QtWidgets.QLabel("Available: 0 | Booked: 0 | Total: 0")
        self.lblSeatCounter.setStyleSheet("font-size: 9pt; color: #888880; font-family: 'Courier New';")
        left_layout.addWidget(self.lblSeatCounter)

        # Bottom film strip
        bottom_frame = QtWidgets.QFrame()
        bottom_frame.setMinimumHeight(30)
        bottom_frame.setMaximumHeight(30)
        bottom_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a0a00, stop:0.4 #2c1a00, stop:0.7 #1a0000, stop:1 #0d0d0d);
                border-top: 2px solid #C8860A;
            }
        """)
        bottom_layout = QtWidgets.QHBoxLayout(bottom_frame)
        bottom_layout.setContentsMargins(10, 2, 10, 2)
        film_lbl2 = QtWidgets.QLabel("▐ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ■ ▌")
        film_lbl2.setStyleSheet("color: #C8860A; font-size: 8px; font-family: 'Courier New';")
        bottom_layout.addStretch()
        bottom_layout.addWidget(film_lbl2)
        bottom_layout.addStretch()
        left_layout.addWidget(bottom_frame)

        root_layout.addWidget(left_frame, stretch=3)

        # RIGHT PANEL: CART
        right_frame = QtWidgets.QFrame()
        right_frame.setStyleSheet("""
            QFrame {
                background-color: #141414;
                border: 1px solid #C8860A;
                border-radius: 8px;
            }
        """)
        right_frame.setMinimumWidth(300)
        cart_panel = QtWidgets.QVBoxLayout(right_frame)
        cart_panel.setSpacing(8)
        cart_panel.setContentsMargins(10, 10, 10, 10)

        cart_title = QtWidgets.QLabel("🛒 BOOKING CART")
        cart_title.setStyleSheet("color: #C8860A; font-size: 12pt; font-weight: bold; font-family: 'Courier New'; letter-spacing: 2px;")
        cart_panel.addWidget(cart_title)

        # Customer name
        cart_panel.addWidget(QtWidgets.QLabel("CUSTOMER NAME:"))
        self.txtCustomer = QtWidgets.QLineEdit()
        self.txtCustomer.setPlaceholderText("Enter customer name...")
        lookup_layout = QtWidgets.QHBoxLayout()
        lookup_layout.addWidget(self.txtCustomer)
        self.btnLookup = QtWidgets.QPushButton("🔍")
        self.btnLookup.setMaximumWidth(32)
        self.btnLookup.setToolTip("Lookup customer")
        self.btnLookup.clicked.connect(self.lookup_customer)
        lookup_layout.addWidget(self.btnLookup)
        cart_panel.addLayout(lookup_layout)

        # Discount checkbox
        self.chkDiscount = QtWidgets.QCheckBox("Senior Citizen / PWD (20% off)")
        self.chkDiscount.stateChanged.connect(self.update_cart_display)
        cart_panel.addWidget(self.chkDiscount)

        self.lblCustomerInfo = QtWidgets.QLabel("")
        self.lblCustomerInfo.setStyleSheet("color: #8e44ad; font-size: 9pt; font-family: 'Courier New';")
        self.lblCustomerInfo.setWordWrap(True)
        cart_panel.addWidget(self.lblCustomerInfo)

        # --- NEW: Email field ---
        cart_panel.addWidget(QtWidgets.QLabel("EMAIL (for booking confirmation):"))
        self.txtEmail = QtWidgets.QLineEdit()
        if self.user_email:
            self.txtEmail.setText(self.user_email)
        self.txtEmail.setPlaceholderText("Enter your email address")
        cart_panel.addWidget(self.txtEmail)

        # Max seats notice
        self.lblMaxNotice = QtWidgets.QLabel(f"Max {MAX_SEATS_PER_BOOKING} seats per booking")
        self.lblMaxNotice.setStyleSheet("color: #888880; font-size: 8pt; font-family: 'Courier New';")
        cart_panel.addWidget(self.lblMaxNotice)

        # Divider
        line = QtWidgets.QFrame()
        line.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        line.setStyleSheet("color: #C8860A; background-color: #C8860A; max-height: 1px;")
        cart_panel.addWidget(line)

        # Cart items scroll area
        self.cartScrollArea = QtWidgets.QScrollArea()
        self.cartScrollArea.setWidgetResizable(True)
        self.cartScrollArea.setMinimumHeight(250)
        self.cartItemsWidget = QtWidgets.QWidget()
        self.cartItemsWidget.setStyleSheet("background-color: #1E1E1E; border-radius: 4px;")
        self.cartItemsLayout = QtWidgets.QVBoxLayout(self.cartItemsWidget)
        self.cartItemsLayout.setSpacing(4)
        self.cartScrollArea.setWidget(self.cartItemsWidget)
        cart_panel.addWidget(self.cartScrollArea)

        # Empty cart label
        self.lblEmptyCart = QtWidgets.QLabel("No seats selected.\nClick a seat to add it.")
        self.lblEmptyCart.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.lblEmptyCart.setStyleSheet("color: #888880; font-size: 9pt; font-family: 'Courier New';")
        self.cartItemsLayout.addWidget(self.lblEmptyCart)
        self.cartItemsLayout.addStretch()

        # Divider
        line2 = QtWidgets.QFrame()
        line2.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        line2.setStyleSheet("color: #C8860A; background-color: #C8860A; max-height: 1px;")
        cart_panel.addWidget(line2)

        # Subtotal, discount, total
        self.lblSubtotal = QtWidgets.QLabel("Subtotal: ₱0.00")
        self.lblSubtotal.setStyleSheet("font-size: 10pt; font-family: 'Courier New';")
        cart_panel.addWidget(self.lblSubtotal)

        self.lblDiscountAmt = QtWidgets.QLabel("")
        self.lblDiscountAmt.setStyleSheet("font-size: 9pt; color: #27ae60; font-family: 'Courier New';")
        cart_panel.addWidget(self.lblDiscountAmt)

        self.lblTotal = QtWidgets.QLabel("Total: ₱0.00")
        self.lblTotal.setStyleSheet("font-size: 14pt; font-weight: bold; color: #27ae60; font-family: 'Courier New';")
        cart_panel.addWidget(self.lblTotal)

        # Buttons
        self.btnClearCart = QtWidgets.QPushButton("🗑️ CLEAR CART")
        self.btnClearCart.setObjectName("btnClearCart")
        self.btnClearCart.clicked.connect(self.clear_selection)
        cart_panel.addWidget(self.btnClearCart)

        self.btnConfirm = QtWidgets.QPushButton("✅ CONFIRM BOOKING")
        self.btnConfirm.setObjectName("btnConfirm")
        self.btnConfirm.clicked.connect(self.confirm_booking)
        cart_panel.addWidget(self.btnConfirm)

        self.btnCancel = QtWidgets.QPushButton("CANCEL")
        self.btnCancel.setObjectName("btnCancel")
        self.btnCancel.clicked.connect(self.reject)
        cart_panel.addWidget(self.btnCancel)

        root_layout.addWidget(right_frame, stretch=1)

    def load_seats(self):
        seats = database.fetch_seat_layout(self.hall_name)
        booked_data = database.fetch_booked_seats_for_schedule(self.schedule_id)
        booked_codes = {b['seat_number'] for b in booked_data}

        if not seats:
            QtWidgets.QMessageBox.warning(self, "No Seats", "No seat layout found for this hall.")
            return

        rows = {}
        for seat in seats:
            row_letter = seat['seat_code'][0]
            rows.setdefault(row_letter, []).append(seat)

        total = len(seats)
        booked_count = len(booked_codes)
        available_count = total - booked_count
        self.lblSeatCounter.setText(f"Available: {available_count}  |  Booked: {booked_count}  |  Total: {total}")

        for row_idx, row_letter in enumerate(sorted(rows.keys())):
            row_seats = sorted(rows[row_letter], key=lambda s: int(s['seat_code'][1:]))

            row_lbl = QtWidgets.QLabel(f" {row_letter} ")
            row_lbl.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            row_lbl.setStyleSheet("font-weight: bold; font-size: 10pt; color: #F5F0E8;")
            self.seat_grid.addWidget(row_lbl, row_idx, 0)

            for seat_idx, seat in enumerate(row_seats):
                seat_code = seat['seat_code']
                category = seat['category']
                is_blocked = bool(seat['is_blocked'])
                is_booked = seat_code in booked_codes

                btn = QtWidgets.QPushButton(seat_code.replace(row_letter, ''))
                btn.setFixedSize(52, 38)
                base = CATEGORY_PRICES.get(category, 250)
                if self.show_time:
                    dyn_price = database.get_dynamic_price(base, self.show_time)
                    price_tip = f"₱{dyn_price:.0f}" + (f" (base ₱{base})" if dyn_price != base else "")
                else:
                    price_tip = f"₱{base:.0f}"
                btn.setToolTip(f"{seat_code}\n{category.capitalize()}\n{price_tip}")

                if is_blocked:
                    btn.setEnabled(False)
                    btn.setStyleSheet(
                        f"background-color: {CATEGORY_COLORS[category]['blocked']};"
                        "color: white; border-radius: 4px; font-size: 8pt;"
                    )
                elif is_booked:
                    btn.setEnabled(False)
                    btn.setStyleSheet(
                        f"background-color: {CATEGORY_COLORS[category]['booked']};"
                        "color: white; border-radius: 4px; font-size: 8pt;"
                    )
                else:
                    btn.setStyleSheet(
                        f"background-color: {CATEGORY_COLORS[category]['available']};"
                        "color: white; border-radius: 4px; font-size: 8pt;"
                    )
                    btn.clicked.connect(
                        lambda checked, s=seat_code, c=category, b=btn: self.toggle_seat(s, c, b)
                    )

                self.seat_buttons[seat_code] = btn
                col = seat_idx + 1
                if seat_idx >= 5:
                    col += 1
                self.seat_grid.addWidget(btn, row_idx, col)

            if row_idx == 0:
                aisle_lbl = QtWidgets.QLabel("│")
                aisle_lbl.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                aisle_lbl.setStyleSheet("color: #888880; font-size: 14pt;")
                self.seat_grid.addWidget(aisle_lbl, row_idx, 6)

    def toggle_seat(self, seat_code, category, btn):
        if seat_code in self.selected_seats:
            del self.selected_seats[seat_code]
            btn.setStyleSheet(
                f"background-color: {CATEGORY_COLORS[category]['available']};"
                "color: white; border-radius: 4px; font-size: 8pt;"
            )
        else:
            if len(self.selected_seats) >= MAX_SEATS_PER_BOOKING:
                QtWidgets.QMessageBox.warning(
                    self, "Limit Reached",
                    f"You can only book up to {MAX_SEATS_PER_BOOKING} seats at a time."
                )
                return
            base_price = CATEGORY_PRICES.get(category, 250.00)
            if self.show_time:
                price = database.get_dynamic_price(base_price, self.show_time)
            else:
                price = base_price
            self.selected_seats[seat_code] = (category, price)
            btn.setStyleSheet(
                f"background-color: {CATEGORY_COLORS[category]['selected']};"
                "color: #1a1a2e; border-radius: 4px; font-size: 8pt; font-weight: bold;"
            )
        self.update_cart_display()

    def lookup_customer(self):
        name = self.txtCustomer.text().strip()
        if not name:
            return
        results = database.search_customer_for_booking(name)
        if not results:
            self.lblCustomerInfo.setText("⚠️ Customer not found in database.")
            self.linked_customer_id = None
            return
        if len(results) == 1:
            c = results[0]
        else:
            names = [r['name'] for r in results]
            chosen, ok = QtWidgets.QInputDialog.getItem(
                self, "Select Customer", "Multiple found:", names, 0, False
            )
            if not ok:
                return
            c = next(r for r in results if r['name'] == chosen)

        self.linked_customer_id = c['id']
        self.txtCustomer.setText(c['name'])
        self.chkDiscount.setChecked(bool(c['is_senior']) or bool(c['is_pwd']))
        points = c.get('loyalty_points', 0) or 0
        spent = float(c.get('total_spent', 0) or 0)
        self.lblCustomerInfo.setText(
            f"✅ Found: {c['name']}  |  ⭐ {points} pts  |  💰 Spent ₱{spent:.2f}"
        )

    def update_cart_display(self):
        while self.cartItemsLayout.count() > 2:
            item = self.cartItemsLayout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not self.selected_seats:
            self.lblEmptyCart.show()
            self.lblSubtotal.setText("Subtotal: ₱0.00")
            self.lblDiscountAmt.setText("")
            self.lblTotal.setText("Total: ₱0.00")
            return

        self.lblEmptyCart.hide()
        discount = self.chkDiscount.isChecked()
        subtotal = sum(price for _, price in self.selected_seats.values())
        discount_amt = subtotal * 0.20 if discount else 0.0
        total = subtotal - discount_amt

        for i, (seat_code, (category, base_price)) in enumerate(self.selected_seats.items()):
            final_price = base_price * 0.80 if discount else base_price
            row_widget = QtWidgets.QWidget()
            row_widget.setStyleSheet("background-color: #1E1E1E; border-radius: 3px;")
            row_layout = QtWidgets.QHBoxLayout(row_widget)
            row_layout.setContentsMargins(4, 2, 4, 2)
            row_layout.setSpacing(6)

            color = CATEGORY_COLORS[category]['available']
            seat_lbl = QtWidgets.QLabel(seat_code)
            seat_lbl.setStyleSheet(
                f"background-color: {color}; color: white; border-radius: 3px;"
                "padding: 2px 6px; font-weight: bold; font-size: 9pt;"
            )
            seat_lbl.setFixedWidth(45)
            row_layout.addWidget(seat_lbl)

            cat_lbl = QtWidgets.QLabel(category.capitalize())
            cat_lbl.setStyleSheet("font-size: 9pt; color: #888880; font-family: 'Courier New';")
            row_layout.addWidget(cat_lbl)

            row_layout.addStretch()

            price_lbl = QtWidgets.QLabel(f"₱{final_price:.2f}")
            price_lbl.setStyleSheet("font-size: 9pt; font-weight: bold; color: #F5F0E8;")
            row_layout.addWidget(price_lbl)

            remove_btn = QtWidgets.QPushButton("✕")
            remove_btn.setFixedSize(24, 24)
            remove_btn.setStyleSheet(
                "background-color: #e74c3c; color: white; border-radius: 3px; font-size: 9pt;"
            )
            remove_btn.clicked.connect(
                lambda checked, s=seat_code, c=category, b=self.seat_buttons.get(seat_code): self.remove_seat(s, c, b)
            )
            row_layout.addWidget(remove_btn)
            self.cartItemsLayout.insertWidget(i, row_widget)

        self.lblSubtotal.setText(f"Subtotal: ₱{subtotal:.2f}")
        if discount:
            self.lblDiscountAmt.setText(f"Discount (20%): -₱{discount_amt:.2f}")
        else:
            self.lblDiscountAmt.setText("")
        self.lblTotal.setText(f"Total: ₱{total:.2f}")

        count = len(self.selected_seats)
        if count >= MAX_SEATS_PER_BOOKING:
            self.lblMaxNotice.setStyleSheet("color: #e74c3c; font-size: 8pt; font-weight: bold; font-family: 'Courier New';")
            self.lblMaxNotice.setText(f"Max seats reached ({MAX_SEATS_PER_BOOKING}/{MAX_SEATS_PER_BOOKING})")
        else:
            self.lblMaxNotice.setStyleSheet("color: #888880; font-size: 8pt; font-family: 'Courier New';")
            self.lblMaxNotice.setText(f"{count}/{MAX_SEATS_PER_BOOKING} seats selected")

    def remove_seat(self, seat_code, category, btn):
        if seat_code in self.selected_seats:
            del self.selected_seats[seat_code]
            if btn:
                btn.setStyleSheet(
                    f"background-color: {CATEGORY_COLORS[category]['available']};"
                    "color: white; border-radius: 4px; font-size: 8pt;"
                )
        self.update_cart_display()

    def clear_selection(self):
        for seat_code, (category, _) in list(self.selected_seats.items()):
            btn = self.seat_buttons.get(seat_code)
            if btn:
                btn.setStyleSheet(
                    f"background-color: {CATEGORY_COLORS[category]['available']};"
                    "color: white; border-radius: 4px; font-size: 8pt;"
                )
        self.selected_seats.clear()
        self.update_cart_display()

    def confirm_booking(self):
        customer = self.txtCustomer.text().strip()
        if not customer:
            QtWidgets.QMessageBox.warning(self, "Input Error", "Please enter a customer name!")
            return
        if not self.selected_seats:
            QtWidgets.QMessageBox.warning(self, "Empty Cart", "Please select at least one seat!")
            return

        # --- NEW: Validate email ---
        email = self.txtEmail.text().strip()
        if not email:
            QtWidgets.QMessageBox.warning(self, "Email Required", "Please enter your email address for confirmation.")
            return

        discount = self.chkDiscount.isChecked()
        seats_to_book = []
        subtotal = 0.0
        for seat_code, (category, base_price) in self.selected_seats.items():
            price = base_price * 0.80 if discount else base_price
            seats_to_book.append((seat_code, category, price))
            subtotal += price

        payment_dlg = PaymentDialog(seats_to_book, subtotal, parent=self)
        if payment_dlg.exec() != QtWidgets.QDialog.DialogCode.Accepted:
            return

        payment_info = payment_dlg.get_payment_result()
        final_total = payment_info['final_total']

        # Save with user_id and email
        success, ticket_ids = database.save_multiple_bookings_with_payment(
            self.schedule_id, customer, seats_to_book, payment_info,
            user_id=self.user_id, customer_email=email
        )

        if success:
            self.booking_confirmed.emit(customer, seats_to_book, final_total)

            receipt_lines = [
                f"{'─'*38}",
                f"   CINESTREAM BOOKING RECEIPT",
                f"{'─'*38}",
                f"  Customer : {customer}",
                f"  Email    : {email}",
                f"  Schedule : {self.schedule_label}",
                f"  Payment  : {payment_info['payment_method']}",
                f"{'─'*38}",
            ]
            for i, (s_code, s_cat, s_price) in enumerate(seats_to_book):
                receipt_lines.append(f"  [{ticket_ids[i]}] {s_code} ({s_cat.capitalize()})  ₱{s_price:.2f}")
            receipt_lines += [
                f"{'─'*38}",
                f"  Subtotal     : ₱{subtotal:.2f}",
                f"  Booking Fee  : ₱{payment_info['booking_fee']:.2f}",
            ]
            if payment_info['promo_code']:
                receipt_lines.append(
                    f"  Promo ({payment_info['promo_code']}) : -₱{payment_info['promo_discount']:.2f}"
                )
            receipt_lines += [
                f"  TOTAL        : ₱{final_total:.2f}",
            ]
            if payment_info['payment_method'] == 'Cash':
                receipt_lines += [
                    f"  Tendered     : ₱{payment_info['amount_tendered']:.2f}",
                    f"  Change       : ₱{payment_info['change_amount']:.2f}",
                ]
            receipt_lines.append(f"{'─'*38}")

            QtWidgets.QMessageBox.information(
                self, "Booking Confirmed!",
                "\n".join(receipt_lines)
            )

            booking_info_list = []
            for i, (s_code, s_cat, s_price) in enumerate(seats_to_book):
                booking_info_list.append({
                    'ticket_id': ticket_ids[i] if i < len(ticket_ids) else 'N/A',
                    'movie': self.schedule_label.split('|')[0].strip(),
                    'schedule': self.schedule_label,
                    'seat': s_code,
                    'category': s_cat,
                    'customer': customer,
                    'price': s_price,
                    'booked_by': 'Cashier'
                })
            print_tickets_for_booking(booking_info_list, parent=self)
            self.accept()
        else:
            QtWidgets.QMessageBox.critical(
                self, "Booking Failed",
                "One or more seats are already booked. Please try again."
            )