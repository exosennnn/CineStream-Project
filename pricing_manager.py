import os
from PyQt6 import QtWidgets, uic
import database

BASE_PRICES = {'premiere': 350, 'regular': 250, 'couple': 400, 'accessible': 200}

class PricingManagerWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "pricing_manager.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Dynamic Pricing Manager")
        self.selected_id = None
        self.btnSave.clicked.connect(self.save_rule)
        self.btnClear.clicked.connect(self.clear_form)
        self.btnDelete.clicked.connect(self.delete_rule)
        self.tableRules.cellClicked.connect(self.load_to_form)
        self.spinMultiplier.valueChanged.connect(self.update_preview)
        self.load_rules()

    def load_rules(self):
        rules = database.fetch_all_pricing_rules()
        self.tableRules.setRowCount(len(rules))
        for i, r in enumerate(rules):
            self.tableRules.setItem(i, 0, QtWidgets.QTableWidgetItem(str(r['id'])))
            self.tableRules.setItem(i, 1, QtWidgets.QTableWidgetItem(r['rule_name']))
            self.tableRules.setItem(i, 2, QtWidgets.QTableWidgetItem(r['day_type'].capitalize()))
            self.tableRules.setItem(i, 3, QtWidgets.QTableWidgetItem(r['time_slot'].capitalize()))
            self.tableRules.setItem(i, 4, QtWidgets.QTableWidgetItem(f"x{r['multiplier']:.2f}"))
            self.tableRules.setItem(i, 5, QtWidgets.QTableWidgetItem('Yes' if r['is_active'] else 'No'))
        self.tableRules.horizontalHeader().setStretchLastSection(True)

    def load_to_form(self, row):
        self.selected_id = int(self.tableRules.item(row, 0).text())
        self.txtRuleName.setText(self.tableRules.item(row, 1).text())
        self.cmbDayType.setCurrentText(self.tableRules.item(row, 2).text().lower())
        self.cmbTimeSlot.setCurrentText(self.tableRules.item(row, 3).text().lower())
        mult_text = self.tableRules.item(row, 4).text().replace('x', '')
        self.spinMultiplier.setValue(float(mult_text))
        self.chkActive.setChecked(self.tableRules.item(row, 5).text() == 'Yes')
        self.lblStatus.setText(f"Editing Rule ID: {self.selected_id}")
        self.lblStatus.setStyleSheet("color: blue;")
        self.update_preview()

    def update_preview(self):
        mult = self.spinMultiplier.value()
        previews = [f"P{int(p * mult)}" for p in BASE_PRICES.values()]
        labels = list(BASE_PRICES.keys())
        text = "  |  ".join([f"{l.capitalize()}: {p}" for l, p in zip(labels, previews)])
        self.lblPreview.setText(f"Preview: {text}")

    def save_rule(self):
        name = self.txtRuleName.text().strip()
        if not name:
            self.lblStatus.setText("Rule name is required!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        day_type = self.cmbDayType.currentText()
        time_slot = self.cmbTimeSlot.currentText()
        multiplier = self.spinMultiplier.value()
        is_active = 1 if self.chkActive.isChecked() else 0
        if self.selected_id:
            success = database.update_pricing_rule(self.selected_id, name, day_type, time_slot, multiplier, is_active)
            msg = "Rule updated!" if success else "Failed to update."
        else:
            success = database.insert_pricing_rule(name, day_type, time_slot, multiplier, is_active)
            msg = "Rule added!" if success else "Failed to add."
        self.lblStatus.setText(msg)
        self.lblStatus.setStyleSheet("color: green;" if success else "color: red;")
        if success:
            self.load_rules()
            self.clear_form()

    def delete_rule(self):
        if not self.selected_id:
            self.lblStatus.setText("Select a rule first!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        confirm = QtWidgets.QMessageBox.question(self, "Confirm Delete", f"Delete rule ID {self.selected_id}?")
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            success = database.delete_pricing_rule(self.selected_id)
            if success:
                self.load_rules()
                self.clear_form()
                self.lblStatus.setText("Rule deleted.")
                self.lblStatus.setStyleSheet("color: green;")

    def clear_form(self):
        self.selected_id = None
        self.txtRuleName.clear()
        self.cmbDayType.setCurrentIndex(0)
        self.cmbTimeSlot.setCurrentIndex(0)
        self.spinMultiplier.setValue(1.0)
        self.chkActive.setChecked(True)
        self.lblStatus.setText("")
        self.update_preview()
