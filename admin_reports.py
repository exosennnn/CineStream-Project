import os
from PyQt6 import QtWidgets, uic, QtCore, QtGui
import database

class AdminReportsWindow(QtWidgets.QMainWindow):
    def __init__(self, current_user):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "admin_reports.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Admin Reports")
        self.current_user = current_user

        # Set default dates
        today = QtCore.QDate.currentDate()
        first_of_month = QtCore.QDate(today.year(), today.month(), 1)
        self.dateFrom.setDate(first_of_month)
        self.dateTo.setDate(today)
        self.dateOccupancy.setDate(today)
        self.dateEOD.setDate(today)

        # Connections
        self.btnFilter.clicked.connect(self.load_overview)
        self.btnThisMonth.clicked.connect(self.set_this_month)
        self.btnExportOverview.clicked.connect(self.export_overview_excel)
        self.btnLoadOccupancy.clicked.connect(self.load_occupancy)
        self.btnLoadBestSellers.clicked.connect(self.load_best_sellers)
        self.btnGenerateEOD.clicked.connect(self.generate_eod)
        self.btnExportEOD.clicked.connect(self.export_eod_pdf)
        self.tableEODHistory.cellClicked.connect(self.load_eod_from_history)

        # Initial load
        self.load_overview()
        self.load_occupancy()
        self.load_best_sellers()
        self.load_eod_history()

    def set_this_month(self):
        today = QtCore.QDate.currentDate()
        self.dateFrom.setDate(QtCore.QDate(today.year(), today.month(), 1))
        self.dateTo.setDate(today)
        self.load_overview()

    # ── OVERVIEW ─────────────────────────────────────────────────
    def load_overview(self):
        date_from = self.dateFrom.date().toString("yyyy-MM-dd")
        date_to = self.dateTo.date().toString("yyyy-MM-dd")
        data = database.fetch_overview_report(date_from, date_to)
        daily = database.fetch_daily_breakdown(date_from, date_to)

        # Summary cards
        total_tickets = sum(d['tickets'] for d in daily)
        total_revenue = sum(float(d['revenue']) for d in daily)
        movie_counts = {}
        for d in daily:
            if d.get('top_movie'):
                movie_counts[d['top_movie']] = movie_counts.get(d['top_movie'], 0) + d['tickets']
        top_movie = max(movie_counts, key=movie_counts.get) if movie_counts else '---'
        avg_occ = data.get('avg_occupancy', 0) or 0

        self.lblTotalTickets.setText(str(total_tickets))
        self.lblTotalRevenue.setText(f"₱{total_revenue:,.2f}")
        self.lblAvgOccupancy.setText(f"{avg_occ:.1f}%")
        self.lblTopMovie.setText(top_movie)

        # Daily breakdown table
        self.tableDailyBreakdown.setRowCount(len(daily))
        for i, d in enumerate(daily):
            self.tableDailyBreakdown.setItem(i, 0, QtWidgets.QTableWidgetItem(str(d['date'])))
            self.tableDailyBreakdown.setItem(i, 1, QtWidgets.QTableWidgetItem(str(d['tickets'])))
            self.tableDailyBreakdown.setItem(i, 2, QtWidgets.QTableWidgetItem(f"₱{float(d['revenue']):,.2f}"))
            self.tableDailyBreakdown.setItem(i, 3, QtWidgets.QTableWidgetItem(d.get('top_movie', '---') or '---'))
            occ = d.get('occupancy', 0) or 0
            occ_item = QtWidgets.QTableWidgetItem(f"{occ:.1f}%")
            if occ >= 80:
                occ_item.setForeground(QtGui.QColor("#27ae60"))
            elif occ >= 50:
                occ_item.setForeground(QtGui.QColor("#f39c12"))
            else:
                occ_item.setForeground(QtGui.QColor("#e74c3c"))
            self.tableDailyBreakdown.setItem(i, 4, occ_item)
        self.tableDailyBreakdown.horizontalHeader().setStretchLastSection(True)

    # ── OCCUPANCY ────────────────────────────────────────────────
    def load_occupancy(self):
        date_str = self.dateOccupancy.date().toString("yyyy-MM-dd")
        records = database.fetch_occupancy_by_date(date_str)
        self.tableOccupancy.setRowCount(len(records))
        for i, r in enumerate(records):
            booked = r['booked']
            total = r['total_seats']
            occ = (booked / total * 100) if total > 0 else 0
            self.tableOccupancy.setItem(i, 0, QtWidgets.QTableWidgetItem(r['movie_title']))
            self.tableOccupancy.setItem(i, 1, QtWidgets.QTableWidgetItem(str(r['show_time'])))
            self.tableOccupancy.setItem(i, 2, QtWidgets.QTableWidgetItem(str(booked)))
            self.tableOccupancy.setItem(i, 3, QtWidgets.QTableWidgetItem(str(total)))
            occ_item = QtWidgets.QTableWidgetItem(f"{occ:.1f}%")
            if occ >= 80:
                occ_item.setForeground(QtGui.QColor("#27ae60"))
            elif occ >= 50:
                occ_item.setForeground(QtGui.QColor("#f39c12"))
            else:
                occ_item.setForeground(QtGui.QColor("#e74c3c"))
            self.tableOccupancy.setItem(i, 4, occ_item)
            self.tableOccupancy.setItem(i, 5, QtWidgets.QTableWidgetItem(f"₱{float(r['revenue']):,.2f}"))
        self.tableOccupancy.horizontalHeader().setStretchLastSection(True)

    # ── BEST SELLERS ─────────────────────────────────────────────
    def load_best_sellers(self):
        records = database.fetch_best_sellers()
        self.tableBestSellers.setRowCount(len(records))
        for i, r in enumerate(records):
            rank_item = QtWidgets.QTableWidgetItem(str(i + 1))
            rank_item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            if i == 0:
                rank_item.setForeground(QtGui.QColor("#f39c12"))
                rank_item.setText("🥇")
            elif i == 1:
                rank_item.setForeground(QtGui.QColor("#95a5a6"))
                rank_item.setText("🥈")
            elif i == 2:
                rank_item.setForeground(QtGui.QColor("#cd7f32"))
                rank_item.setText("🥉")
            self.tableBestSellers.setItem(i, 0, rank_item)
            self.tableBestSellers.setItem(i, 1, QtWidgets.QTableWidgetItem(r['movie_title']))
            self.tableBestSellers.setItem(i, 2, QtWidgets.QTableWidgetItem(str(r['tickets_sold'])))
            self.tableBestSellers.setItem(i, 3, QtWidgets.QTableWidgetItem(f"₱{float(r['revenue']):,.2f}"))
            self.tableBestSellers.setItem(i, 4, QtWidgets.QTableWidgetItem(f"{float(r['occupancy']):.1f}%"))
        self.tableBestSellers.horizontalHeader().setStretchLastSection(True)

    # ── END OF DAY ───────────────────────────────────────────────
    def generate_eod(self):
        date_str = self.dateEOD.date().toString("yyyy-MM-dd")
        data = database.fetch_eod_data(date_str)

        if not data or data['total_tickets'] == 0:
            self.txtEODReport.setPlainText(f"No bookings found for {date_str}.")
            return

        # Build report text
        lines = [
            "=" * 50,
            "        CINESTREAM END OF DAY REPORT",
            "=" * 50,
            f"  Date         : {date_str}",
            f"  Generated At : {QtCore.QDateTime.currentDateTime().toString('yyyy-MM-dd HH:mm:ss')}",
            f"  Generated By : {self.current_user['username']}",
            "=" * 50,
            "",
            "  SUMMARY",
            "-" * 50,
            f"  Total Tickets Sold  : {data['total_tickets']}",
            f"  Total Revenue       : ₱{float(data['total_revenue']):,.2f}",
            f"  Total Bookings      : {data['total_bookings']}",
            f"  Average Occupancy   : {data['avg_occupancy']:.1f}%",
            "",
            "  BREAKDOWN BY MOVIE",
            "-" * 50,
        ]

        for m in data['movies']:
            lines.append(
                f"  {m['title']:<25} {m['tickets']:>4} tickets  ₱{float(m['revenue']):>10,.2f}"
            )

        lines += [
            "",
            "  PAYMENT METHODS",
            "-" * 50,
        ]
        for p in data['payments']:
            lines.append(
                f"  {p['payment_method']:<20} {p['count']:>4} transactions  ₱{float(p['amount']):>10,.2f}"
            )

        lines += [
            "",
            "=" * 50,
            f"  TOTAL REVENUE : ₱{float(data['total_revenue']):,.2f}",
            "=" * 50,
        ]

        report_text = "\n".join(lines)
        self.txtEODReport.setPlainText(report_text)

        # Save to database
        database.save_eod_report(
            date_str,
            data['total_tickets'],
            data['total_revenue'],
            data['total_bookings'],
            self.current_user['username']
        )
        self.load_eod_history()
        QtWidgets.QMessageBox.information(self, "Done", f"EOD Report generated for {date_str}!")

    def export_eod_pdf(self):
        report_text = self.txtEODReport.toPlainText()
        if not report_text:
            QtWidgets.QMessageBox.warning(self, "No Report", "Generate a report first!")
            return
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import mm
            import tempfile, os, sys

            date_str = self.dateEOD.date().toString("yyyy-MM-dd")
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf",
                                              prefix=f"CineStream_EOD_{date_str}_")
            path = tmp.name
            tmp.close()

            doc = SimpleDocTemplate(path, pagesize=A4,
                                    topMargin=15*mm, bottomMargin=15*mm,
                                    leftMargin=20*mm, rightMargin=20*mm)
            styles = getSampleStyleSheet()
            mono_style = ParagraphStyle('mono', fontName='Courier', fontSize=9, leading=14)

            story = []
            for line in report_text.split('\n'):
                story.append(Paragraph(line.replace(' ', '&nbsp;'), mono_style))

            doc.build(story)

            if sys.platform == "win32":
                os.startfile(path)
            QtWidgets.QMessageBox.information(self, "Exported", f"PDF saved:\n{path}")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Export failed: {e}")

    def load_eod_history(self):
        records = database.fetch_eod_history()
        self.tableEODHistory.setRowCount(len(records))
        for i, r in enumerate(records):
            self.tableEODHistory.setItem(i, 0, QtWidgets.QTableWidgetItem(str(r['report_date'])))
            self.tableEODHistory.setItem(i, 1, QtWidgets.QTableWidgetItem(str(r['total_tickets'])))
            self.tableEODHistory.setItem(i, 2, QtWidgets.QTableWidgetItem(f"₱{float(r['total_revenue']):,.2f}"))
            self.tableEODHistory.setItem(i, 3, QtWidgets.QTableWidgetItem(r['generated_by'] or ''))
            self.tableEODHistory.setItem(i, 4, QtWidgets.QTableWidgetItem(str(r['generated_at'])))
        self.tableEODHistory.horizontalHeader().setStretchLastSection(True)

    def load_eod_from_history(self, row):
        date_str = self.tableEODHistory.item(row, 0).text()
        self.dateEOD.setDate(QtCore.QDate.fromString(date_str, "yyyy-MM-dd"))
        self.generate_eod()

    # ── EXPORT EXCEL ─────────────────────────────────────────────
    def export_overview_excel(self):
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment

            date_from = self.dateFrom.date().toString("yyyy-MM-dd")
            date_to = self.dateTo.date().toString("yyyy-MM-dd")
            daily = database.fetch_daily_breakdown(date_from, date_to)

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Overview Report"

            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill("solid", fgColor="1a1a2e")
            headers = ["Date", "Tickets", "Revenue", "Top Movie", "Occupancy %"]
            for col, h in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=h)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center")

            total_rev = 0.0
            total_tickets = 0
            for row_idx, d in enumerate(daily, 2):
                ws.cell(row=row_idx, column=1, value=str(d['date']))
                ws.cell(row=row_idx, column=2, value=d['tickets'])
                ws.cell(row=row_idx, column=3, value=float(d['revenue']))
                ws.cell(row=row_idx, column=4, value=d.get('top_movie', '') or '')
                ws.cell(row=row_idx, column=5, value=f"{d.get('occupancy', 0):.1f}%")
                total_rev += float(d['revenue'])
                total_tickets += d['tickets']

            total_row = len(daily) + 2
            ws.cell(row=total_row, column=1, value="TOTAL").font = Font(bold=True)
            ws.cell(row=total_row, column=2, value=total_tickets).font = Font(bold=True)
            ws.cell(row=total_row, column=3, value=total_rev).font = Font(bold=True)

            for col in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col)
                ws.column_dimensions[col[0].column_letter].width = max_len + 4

            path, _ = QtWidgets.QFileDialog.getSaveFileName(
                self, "Save Excel",
                f"CineStream_Report_{date_from}_to_{date_to}.xlsx",
                "Excel Files (*.xlsx)"
            )
            if path:
                wb.save(path)
                QtWidgets.QMessageBox.information(self, "Exported", f"Saved to:\n{path}")
        except ImportError:
            QtWidgets.QMessageBox.critical(self, "Error", "openpyxl not installed!\nRun: pip install openpyxl")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Export failed: {e}")