import os
from PyQt6 import QtWidgets, uic
import database

class PromoManagerWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "promo_manager.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Promo Code Manager")
        self.selected_promo_id = None

        # Set a comfortable initial size (user can resize)
        self.resize(850, 600)

        # Ensure the left panel doesn't get too narrow
        if hasattr(self, 'frameForm'):
            self.frameForm.setMinimumWidth(280)

        # Connect signals
        self.btnSave.clicked.connect(self.save_promo)
        self.btnClear.clicked.connect(self.clear_form)
        self.btnDelete.clicked.connect(self.delete_promo)
        self.tablePromos.cellClicked.connect(self.load_promo_to_form)

        self.load_promos()

    def load_promos(self):
        try:
            promos = database.fetch_all_promos()
        except Exception as e:
            self.show_error(f"Database error: {e}")
            return
        self.tablePromos.setRowCount(len(promos))
        for i, p in enumerate(promos):
            self.tablePromos.setItem(i, 0, QtWidgets.QTableWidgetItem(str(p['id'])))
            self.tablePromos.setItem(i, 1, QtWidgets.QTableWidgetItem(p['code']))
            self.tablePromos.setItem(i, 2, QtWidgets.QTableWidgetItem(p['discount_type']))
            self.tablePromos.setItem(i, 3, QtWidgets.QTableWidgetItem(str(p['discount_value'])))
            self.tablePromos.setItem(i, 4, QtWidgets.QTableWidgetItem(str(p['used_count'])))
            self.tablePromos.setItem(i, 5, QtWidgets.QTableWidgetItem("Yes" if p['is_active'] else "No"))
        header = self.tablePromos.horizontalHeader()
        header.setStretchLastSection(True)

    def load_promo_to_form(self, row):
        self.selected_promo_id = int(self.tablePromos.item(row, 0).text())
        promo = database.fetch_promo_code(self.tablePromos.item(row, 1).text())
        if not promo:
            return
        self.txtCode.setText(promo['code'])
        self.cmbType.setCurrentText(promo['discount_type'])
        self.spinValue.setValue(float(promo['discount_value']))
        self.spinMinPurchase.setValue(float(promo['min_purchase']))
        self.spinLimit.setValue(int(promo['usage_limit']))
        self.chkActive.setChecked(bool(promo['is_active']))
        self.lblStatus.setText(f"✏️ Editing: {promo['code']}")
        self.lblStatus.setStyleSheet("color: blue;")

    def save_promo(self):
        code = self.txtCode.text().strip().upper()
        if not code:
            self.lblStatus.setText("❌ Promo code is required!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        discount_type = self.cmbType.currentText()
        discount_value = self.spinValue.value()
        min_purchase = self.spinMinPurchase.value()
        usage_limit = self.spinLimit.value()
        is_active = self.chkActive.isChecked()

        try:
            if self.selected_promo_id:
                success = database.update_promo(
                    self.selected_promo_id, code, discount_type, discount_value,
                    min_purchase, usage_limit, is_active
                )
                msg = "✅ Promo updated!" if success else "❌ Failed to update."
            else:
                success = database.insert_promo(
                    code, discount_type, discount_value, min_purchase, usage_limit, is_active
                )
                msg = "✅ Promo added!" if success else "❌ Failed to add."
            self.lblStatus.setText(msg)
            self.lblStatus.setStyleSheet("color: green;" if success else "color: red;")
            if success:
                self.load_promos()
                self.clear_form()
        except Exception as e:
            self.show_error(f"Error saving promo: {e}")

    def delete_promo(self):
        if not self.selected_promo_id:
            self.lblStatus.setText("❌ Select a promo first!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        confirm = QtWidgets.QMessageBox.question(
            self, "Confirm Delete",
            f"Delete promo code?",
            QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No
        )
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            try:
                success = database.delete_promo(self.selected_promo_id)
                if success:
                    self.load_promos()
                    self.clear_form()
                    self.lblStatus.setText("✅ Deleted.")
                    self.lblStatus.setStyleSheet("color: green;")
                else:
                    self.lblStatus.setText("❌ Failed to delete.")
                    self.lblStatus.setStyleSheet("color: red;")
            except Exception as e:
                self.show_error(f"Error deleting promo: {e}")

    def clear_form(self):
        self.selected_promo_id = None
        self.txtCode.clear()
        self.cmbType.setCurrentIndex(0)
        self.spinValue.setValue(10)
        self.spinMinPurchase.setValue(0)
        self.spinLimit.setValue(100)
        self.chkActive.setChecked(True)
        self.lblStatus.setText("")

    def show_error(self, message):
        msg = QtWidgets.QMessageBox(self)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.setIcon(QtWidgets.QMessageBox.Icon.Critical)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #0D0D0D;
                color: #F5F0E8;
            }
            QMessageBox QLabel {
                color: #F5F0E8;
                font-family: 'Courier New', monospace;
            }
            QPushButton {
                background-color: #1E1E1E;
                color: #F5F0E8;
                border: 1px solid #C8860A;
                border-radius: 4px;
                padding: 6px 12px;
                font-family: 'Courier New', monospace;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #C8860A;
                color: #0D0D0D;
            }
        """)
        msg.exec()