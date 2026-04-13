import os
from PyQt6 import QtWidgets, QtCore
import database

BOOKING_FEE = 15.00  # Per ticket convenience fee

DARK_STYLE = """
QDialog {
    background-color: #0D0D0D;
}
QLabel {
    color: #F5F0E8;
    font-family: 'Courier New', monospace;
}
QGroupBox {
    color: #C8860A;
    border: 1px solid #C8860A;
    border-radius: 4px;
    margin-top: 8px;
    font-family: 'Courier New', monospace;
    font-weight: bold;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px 0 5px;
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
QDoubleSpinBox {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #333330;
    border-radius: 4px;
    padding: 5px;
    font-family: 'Courier New', monospace;
}
QDoubleSpinBox:focus {
    border: 1px solid #C8860A;
}
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    border: none;
    background-color: #2C2C2C;
}
QDoubleSpinBox::up-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 4px solid #C8860A;
}
QDoubleSpinBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 4px solid #C8860A;
}
QRadioButton {
    color: #F5F0E8;
    font-family: 'Courier New', monospace;
    spacing: 8px;
}
QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border-radius: 8px;
    border: 1px solid #C8860A;
    background-color: #1E1E1E;
}
QRadioButton::indicator:checked {
    background-color: #C8860A;
}
QPushButton {
    font-family: 'Courier New', monospace;
    border-radius: 4px;
    padding: 5px 12px;
}
QPushButton#btnConfirm {
    background-color: #27ae60;
    color: white;
    font-weight: bold;
    padding: 8px;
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
QPushButton#btnApplyPromo {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
}
QPushButton#btnApplyPromo:hover {
    background-color: #C8860A;
    color: #0D0D0D;
}
"""

class PaymentDialog(QtWidgets.QDialog):
    """
    Payment dialog shown before confirming a booking.
    Handles payment method, promo codes, booking fee, and change calculation.
    """
    def __init__(self, seats: list, subtotal: float, parent=None):
        super().__init__(parent)
        self.seats = seats
        self.subtotal = subtotal
        self.promo_discount = 0.0
        self.promo_applied = None
        self.final_total = 0.0

        self.setWindowTitle("Payment")
        self.setMinimumSize(450, 550)
        self.setStyleSheet(DARK_STYLE)
        self.setup_ui()
        self.calculate_total()

    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setSpacing(10)

        # Title
        title = QtWidgets.QLabel("💳 PAYMENT DETAILS")
        title.setStyleSheet("font-size: 14pt; font-weight: bold; color: #C8860A;")
        layout.addWidget(title)

        # Order summary
        summary_box = QtWidgets.QGroupBox("ORDER SUMMARY")
        summary_layout = QtWidgets.QVBoxLayout(summary_box)
        for seat_code, category, price in self.seats:
            row = QtWidgets.QHBoxLayout()
            row.addWidget(QtWidgets.QLabel(f"  {seat_code} ({category.capitalize()})"))
            price_lbl = QtWidgets.QLabel(f"₱{price:.2f}")
            price_lbl.setStyleSheet("font-weight: bold;")
            row.addStretch()
            row.addWidget(price_lbl)
            summary_layout.addLayout(row)
        layout.addWidget(summary_box)

        # Booking fee notice
        fee_lbl = QtWidgets.QLabel(f"📋 Booking Fee: ₱{BOOKING_FEE:.2f} per ticket")
        fee_lbl.setStyleSheet("color: #888880; font-size: 9pt;")
        layout.addWidget(fee_lbl)

        # Promo code
        promo_layout = QtWidgets.QHBoxLayout()
        promo_layout.addWidget(QtWidgets.QLabel("PROMO CODE:"))
        self.txtPromo = QtWidgets.QLineEdit()
        self.txtPromo.setPlaceholderText("Enter promo code...")
        self.txtPromo.setMaximumWidth(150)
        promo_layout.addWidget(self.txtPromo)
        self.btnApplyPromo = QtWidgets.QPushButton("Apply")
        self.btnApplyPromo.setObjectName("btnApplyPromo")
        self.btnApplyPromo.setMaximumWidth(70)
        self.btnApplyPromo.clicked.connect(self.apply_promo)
        promo_layout.addWidget(self.btnApplyPromo)
        self.lblPromoStatus = QtWidgets.QLabel("")
        self.lblPromoStatus.setStyleSheet("color: #27ae60; font-size: 9pt;")
        promo_layout.addWidget(self.lblPromoStatus)
        promo_layout.addStretch()
        layout.addLayout(promo_layout)

        # Totals breakdown
        totals_box = QtWidgets.QGroupBox("TOTALS")
        totals_layout = QtWidgets.QFormLayout(totals_box)

        self.lblSubtotalVal = QtWidgets.QLabel(f"₱{self.subtotal:.2f}")
        totals_layout.addRow("Subtotal:", self.lblSubtotalVal)

        self.lblBookingFeeVal = QtWidgets.QLabel(f"₱{BOOKING_FEE * len(self.seats):.2f}")
        totals_layout.addRow(f"Booking Fee ({len(self.seats)} ticket(s)):", self.lblBookingFeeVal)

        self.lblPromoDiscountVal = QtWidgets.QLabel("₱0.00")
        self.lblPromoDiscountVal.setStyleSheet("color: #27ae60;")
        totals_layout.addRow("Promo Discount:", self.lblPromoDiscountVal)

        self.lblTotalVal = QtWidgets.QLabel("₱0.00")
        self.lblTotalVal.setStyleSheet("font-size: 14pt; font-weight: bold; color: #27ae60;")
        totals_layout.addRow("TOTAL:", self.lblTotalVal)
        layout.addWidget(totals_box)

        # Payment method
        method_box = QtWidgets.QGroupBox("PAYMENT METHOD")
        method_layout = QtWidgets.QVBoxLayout(method_box)
        self.paymentGroup = QtWidgets.QButtonGroup(self)
        for method in ["Cash", "GCash", "Maya", "Credit/Debit Card"]:
            radio = QtWidgets.QRadioButton(method)
            if method == "Cash":
                radio.setChecked(True)
            self.paymentGroup.addButton(radio)
            method_layout.addWidget(radio)
        layout.addWidget(method_box)

        # Cash tendered (shown only for cash)
        self.cashBox = QtWidgets.QGroupBox("CASH PAYMENT")
        cash_layout = QtWidgets.QFormLayout(self.cashBox)
        self.spinTendered = QtWidgets.QDoubleSpinBox()
        self.spinTendered.setRange(0, 100000)
        self.spinTendered.setDecimals(2)
        self.spinTendered.setPrefix("₱")
        self.spinTendered.valueChanged.connect(self.calculate_change)
        cash_layout.addRow("Amount Tendered:", self.spinTendered)
        self.lblChange = QtWidgets.QLabel("Change: ₱0.00")
        self.lblChange.setStyleSheet("font-size: 11pt; font-weight: bold; color: #27ae60;")
        cash_layout.addRow(self.lblChange)
        layout.addWidget(self.cashBox)

        # Show/hide cash box based on payment method
        for btn in self.paymentGroup.buttons():
            btn.toggled.connect(self.on_payment_method_changed)

        # Confirm/Cancel buttons
        btn_layout = QtWidgets.QHBoxLayout()
        self.btnCancel = QtWidgets.QPushButton("CANCEL")
        self.btnCancel.setObjectName("btnCancel")
        self.btnCancel.clicked.connect(self.reject)
        self.btnConfirm = QtWidgets.QPushButton("✅ CONFIRM PAYMENT")
        self.btnConfirm.setObjectName("btnConfirm")
        self.btnConfirm.clicked.connect(self.confirm_payment)
        btn_layout.addWidget(self.btnCancel)
        btn_layout.addWidget(self.btnConfirm)
        layout.addLayout(btn_layout)

    def calculate_total(self):
        booking_fee_total = BOOKING_FEE * len(self.seats)
        total_before_promo = self.subtotal + booking_fee_total
        self.final_total = total_before_promo - self.promo_discount

        self.lblSubtotalVal.setText(f"₱{self.subtotal:.2f}")
        self.lblBookingFeeVal.setText(f"₱{booking_fee_total:.2f}")
        self.lblPromoDiscountVal.setText(f"-₱{self.promo_discount:.2f}")
        self.lblTotalVal.setText(f"₱{self.final_total:.2f}")
        self.spinTendered.setMinimum(self.final_total)
        self.spinTendered.setValue(self.final_total)
        self.calculate_change()

    def apply_promo(self):
        code = self.txtPromo.text().strip().upper()
        if not code:
            return

        promo = database.fetch_promo_code(code)
        if not promo:
            self.lblPromoStatus.setText("❌ Invalid code")
            self.lblPromoStatus.setStyleSheet("color: red; font-size: 9pt;")
            self.promo_discount = 0.0
            self.promo_applied = None
            self.calculate_total()
            return

        if not promo['is_active']:
            self.lblPromoStatus.setText("❌ Code is inactive")
            self.lblPromoStatus.setStyleSheet("color: red; font-size: 9pt;")
            return

        if promo['expires_at'] and str(promo['expires_at']) < str(QtCore.QDate.currentDate().toString("yyyy-MM-dd")):
            self.lblPromoStatus.setText("❌ Code has expired")
            self.lblPromoStatus.setStyleSheet("color: red; font-size: 9pt;")
            return

        if promo['used_count'] >= promo['usage_limit']:
            self.lblPromoStatus.setText("❌ Code limit reached")
            self.lblPromoStatus.setStyleSheet("color: red; font-size: 9pt;")
            return

        if self.subtotal < float(promo['min_purchase']):
            self.lblPromoStatus.setText(f"❌ Min purchase ₱{promo['min_purchase']:.2f}")
            self.lblPromoStatus.setStyleSheet("color: red; font-size: 9pt;")
            return

        if promo['discount_type'] == 'percent':
            self.promo_discount = self.subtotal * (float(promo['discount_value']) / 100)
            self.lblPromoStatus.setText(f"✅ {promo['discount_value']:.0f}% off applied!")
        else:
            self.promo_discount = float(promo['discount_value'])
            self.lblPromoStatus.setText(f"✅ ₱{promo['discount_value']:.2f} off applied!")

        self.lblPromoStatus.setStyleSheet("color: #27ae60; font-size: 9pt;")
        self.promo_applied = code
        self.calculate_total()

    def calculate_change(self):
        tendered = self.spinTendered.value()
        change = tendered - self.final_total
        if change < 0:
            self.lblChange.setText(f"Change: ₱0.00  ⚠️ Insufficient")
            self.lblChange.setStyleSheet("font-size: 11pt; font-weight: bold; color: #e74c3c;")
        else:
            self.lblChange.setText(f"Change: ₱{change:.2f}")
            self.lblChange.setStyleSheet("font-size: 11pt; font-weight: bold; color: #27ae60;")

    def on_payment_method_changed(self):
        selected = self.get_payment_method()
        self.cashBox.setVisible(selected == "Cash")

    def get_payment_method(self):
        for btn in self.paymentGroup.buttons():
            if btn.isChecked():
                return btn.text()
        return "Cash"

    def confirm_payment(self):
        method = self.get_payment_method()
        if method == "Cash":
            tendered = self.spinTendered.value()
            if tendered < self.final_total:
                QtWidgets.QMessageBox.warning(
                    self, "Insufficient Amount",
                    f"Amount tendered (₱{tendered:.2f}) is less than total (₱{self.final_total:.2f})"
                )
                return

        # Custom-styled confirmation message box
        msg_box = QtWidgets.QMessageBox(self)
        msg_box.setWindowTitle("Confirm Booking")
        msg_box.setText(f"Proceed with payment of ₱{self.final_total:.2f} using {method}?")
        msg_box.setIcon(QtWidgets.QMessageBox.Icon.Question)
        msg_box.setStandardButtons(
            QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No
        )
        msg_box.setDefaultButton(QtWidgets.QMessageBox.StandardButton.Yes)
        msg_box.setStyleSheet("""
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
        if msg_box.exec() == QtWidgets.QMessageBox.StandardButton.Yes:
            self.accept()

    def get_payment_result(self):
        method = self.get_payment_method()
        tendered = self.spinTendered.value() if method == "Cash" else self.final_total
        change = max(0.0, tendered - self.final_total) if method == "Cash" else 0.0
        return {
            'payment_method': method,
            'booking_fee': BOOKING_FEE * len(self.seats),
            'promo_code': self.promo_applied,
            'promo_discount': self.promo_discount,
            'amount_tendered': tendered,
            'change_amount': change,
            'final_total': self.final_total
        }