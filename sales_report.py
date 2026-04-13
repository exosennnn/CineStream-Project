import os
from PyQt6 import QtWidgets, uic, QtCore
import database

class SalesReportWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "sales_report.ui")
        uic.loadUi(ui_path, self)

        self.setWindowTitle("CineStream | Sales Report")
        self.records = []

        # Set default date to today
        self.dateFilter.setDate(QtCore.QDate.currentDate())

        # Connections
        self.btnFilter.clicked.connect(self.load_report)
        self.btnToday.clicked.connect(self.set_today)
        self.btnExportExcel.clicked.connect(self.export_to_excel)

        self.load_report()

    def set_today(self):
        self.dateFilter.setDate(QtCore.QDate.currentDate())
        self.load_report()

    def load_report(self):
        """Load sales for selected date."""
        date_str = self.dateFilter.date().toString("yyyy-MM-dd")
        self.records = database.fetch_sales_by_date(date_str)
        self.tableSales.setRowCount(len(self.records))

        total_revenue = 0.0
        movie_counts = {}

        for i, r in enumerate(self.records):
            self.tableSales.setItem(i, 0, QtWidgets.QTableWidgetItem(str(r['ticket_id'])))
            self.tableSales.setItem(i, 1, QtWidgets.QTableWidgetItem(r['movie_title']))
            self.tableSales.setItem(i, 2, QtWidgets.QTableWidgetItem(str(r['show_time'])))
            self.tableSales.setItem(i, 3, QtWidgets.QTableWidgetItem(r['seat_number']))
            self.tableSales.setItem(i, 4, QtWidgets.QTableWidgetItem(r['customer_name']))
            self.tableSales.setItem(i, 5, QtWidgets.QTableWidgetItem(f"₱{r['price']}"))
            total_revenue += float(r['price'])
            movie_counts[r['movie_title']] = movie_counts.get(r['movie_title'], 0) + 1

        self.tableSales.horizontalHeader().setStretchLastSection(True)

        # Update summary
        top_movie = max(movie_counts, key=movie_counts.get) if movie_counts else "---"
        self.lblTotalTickets.setText(f"🎟️ Tickets Sold: {len(self.records)}")
        self.lblTotalRevenue.setText(f"💰 Total Revenue: ₱{total_revenue:.2f}")
        self.lblTopMovie.setText(f"🎬 Top Movie: {top_movie}")

    def export_to_excel(self):
        """Export current report to Excel."""
        if not self.records:
            QtWidgets.QMessageBox.warning(self, "No Data", "No records to export!")
            return

        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment

            date_str = self.dateFilter.date().toString("yyyy-MM-dd")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = f"Sales {date_str}"

            # Header style
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill("solid", fgColor="1a1a2e")

            headers = ["Ticket ID", "Movie", "Show Time", "Seat", "Customer", "Price"]
            for col, h in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=h)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center")

            # Data rows
            total = 0.0
            for row_idx, r in enumerate(self.records, 2):
                ws.cell(row=row_idx, column=1, value=r['ticket_id'])
                ws.cell(row=row_idx, column=2, value=r['movie_title'])
                ws.cell(row=row_idx, column=3, value=str(r['show_time']))
                ws.cell(row=row_idx, column=4, value=r['seat_number'])
                ws.cell(row=row_idx, column=5, value=r['customer_name'])
                ws.cell(row=row_idx, column=6, value=float(r['price']))
                total += float(r['price'])

            # Total row
            total_row = len(self.records) + 2
            ws.cell(row=total_row, column=5, value="TOTAL").font = Font(bold=True)
            ws.cell(row=total_row, column=6, value=total).font = Font(bold=True)

            # Auto column width
            for col in ws.columns:
                max_len = max(len(str(cell.value or "")) for cell in col)
                ws.column_dimensions[col[0].column_letter].width = max_len + 4

            # Save file dialog
            path, _ = QtWidgets.QFileDialog.getSaveFileName(
                self, "Save Excel File",
                f"CineStream_Sales_{date_str}.xlsx",
                "Excel Files (*.xlsx)"
            )
            if path:
                wb.save(path)
                QtWidgets.QMessageBox.information(self, "Success", f"Report exported to:\n{path}")

        except ImportError:
            QtWidgets.QMessageBox.critical(self, "Error", "openpyxl not installed!\nRun: pip install openpyxl")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Export failed: {e}")


def print_ticket_pdf(booking_info):
    """
    Generates a PDF ticket and opens it.
    booking_info = {
        'ticket_id', 'movie', 'schedule', 'seat',
        'customer', 'price', 'booked_by'
    }
    """
    try:
        from reportlab.lib.pagesizes import A6
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        import tempfile, subprocess, sys

        # Create temp PDF file
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf", prefix="CineStream_Ticket_")
        path = tmp.name
        tmp.close()

        doc = SimpleDocTemplate(path, pagesize=A6,
                                topMargin=10*mm, bottomMargin=10*mm,
                                leftMargin=10*mm, rightMargin=10*mm)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('title', fontSize=16, fontName='Helvetica-Bold',
                                     alignment=1, textColor=colors.HexColor("#1a1a2e"))
        label_style = ParagraphStyle('label', fontSize=9, fontName='Helvetica-Bold',
                                     textColor=colors.grey)
        value_style = ParagraphStyle('value', fontSize=11, fontName='Helvetica',
                                     textColor=colors.black)
        price_style = ParagraphStyle('price', fontSize=18, fontName='Helvetica-Bold',
                                     alignment=1, textColor=colors.HexColor("#27ae60"))

        story = [
            Paragraph("🎬 CineStream", title_style),
            Paragraph("Official Booking Ticket", styles['Normal']),
            Spacer(1, 5*mm),
            HRFlowable(width="100%", thickness=1, color=colors.grey),
            Spacer(1, 3*mm),
            Paragraph("MOVIE", label_style),
            Paragraph(booking_info['movie'], value_style),
            Spacer(1, 2*mm),
            Paragraph("SCHEDULE", label_style),
            Paragraph(booking_info['schedule'], value_style),
            Spacer(1, 2*mm),
            Paragraph("SEAT", label_style),
            Paragraph(booking_info['seat'], value_style),
            Spacer(1, 2*mm),
            Paragraph("CUSTOMER", label_style),
            Paragraph(booking_info['customer'], value_style),
            Spacer(1, 2*mm),
            Paragraph("TICKET ID", label_style),
            Paragraph(f"#{booking_info['ticket_id']}", value_style),
            Spacer(1, 3*mm),
            HRFlowable(width="100%", thickness=1, color=colors.grey),
            Spacer(1, 3*mm),
            Paragraph(f"₱{booking_info['price']:.2f}", price_style),
            Spacer(1, 2*mm),
            Paragraph(f"Issued by: {booking_info['booked_by']}", styles['Normal']),
        ]

        doc.build(story)

        # Open PDF automatically
        if sys.platform == "win32":
            os.startfile(path)
        else:
            subprocess.call(["open", path])

        return True

    except ImportError:
        QtWidgets.QMessageBox.critical(None, "Error", "reportlab not installed!\nRun: pip install reportlab")
        return False
    except Exception as e:
        QtWidgets.QMessageBox.critical(None, "Error", f"PDF generation failed: {e}")
        return False