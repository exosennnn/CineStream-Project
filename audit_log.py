import os
from PyQt6 import QtWidgets, uic, QtCore
import database

class AuditLogWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "audit_log.ui")
        uic.loadUi(ui_path, self)

        self.setWindowTitle("CineStream | Audit Log")
        self.dateFilter.setDate(QtCore.QDate.currentDate())

        self.btnFilter.clicked.connect(self.load_filtered)
        self.btnAll.clicked.connect(self.load_all)

        self.load_all()

    def load_all(self):
        records = database.fetch_audit_log()
        self._populate(records)

    def load_filtered(self):
        date_str = self.dateFilter.date().toString("yyyy-MM-dd")
        records = database.fetch_audit_log(date_str)
        self._populate(records)

    def _populate(self, records):
        self.tableLog.setRowCount(len(records))
        for i, r in enumerate(records):
            self.tableLog.setItem(i, 0, QtWidgets.QTableWidgetItem(str(r['id'])))
            self.tableLog.setItem(i, 1, QtWidgets.QTableWidgetItem(r['username'] or ''))
            self.tableLog.setItem(i, 2, QtWidgets.QTableWidgetItem(r['action']))
            self.tableLog.setItem(i, 3, QtWidgets.QTableWidgetItem(r['details'] or ''))
            self.tableLog.setItem(i, 4, QtWidgets.QTableWidgetItem(str(r['performed_at'])))
        self.tableLog.horizontalHeader().setStretchLastSection(True)