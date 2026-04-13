import os
import tempfile
import sys
import qrcode
from PIL import Image
from reportlab.lib.pagesizes import A6
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from PyQt6 import QtWidgets


def generate_qr_code(data: str) -> str:
    """Generates a QR code image and returns the temp file path."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=6,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1a1a2e", back_color="white")
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png", prefix="cinestream_qr_")
    img.save(tmp.name)
    tmp.close()
    return tmp.name


def generate_ticket_pdf(booking_info: dict) -> str:
    """
    Generates a PDF e-ticket with QR code.
    booking_info keys:
        ticket_id, movie, schedule, seat, category,
        customer, price, booked_by
    Returns path to generated PDF.
    """
    # QR code data — encode ticket info as string
    qr_data = (
        f"CINESTREAM TICKET\n"
        f"ID: {booking_info['ticket_id']}\n"
        f"Movie: {booking_info['movie']}\n"
        f"Seat: {booking_info['seat']}\n"
        f"Customer: {booking_info['customer']}\n"
        f"Price: PHP {booking_info['price']:.2f}"
    )
    qr_path = generate_qr_code(qr_data)

    # PDF path
    tmp_pdf = tempfile.NamedTemporaryFile(
        delete=False, suffix=".pdf",
        prefix=f"CineStream_Ticket_{booking_info['ticket_id']}_"
    )
    pdf_path = tmp_pdf.name
    tmp_pdf.close()

    doc = SimpleDocTemplate(
        pdf_path, pagesize=A6,
        topMargin=8*mm, bottomMargin=8*mm,
        leftMargin=8*mm, rightMargin=8*mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'title', fontSize=14, fontName='Helvetica-Bold',
        alignment=1, textColor=colors.HexColor("#1a1a2e"), spaceAfter=2
    )
    subtitle_style = ParagraphStyle(
        'subtitle', fontSize=8, fontName='Helvetica',
        alignment=1, textColor=colors.grey, spaceAfter=4
    )
    label_style = ParagraphStyle(
        'label', fontSize=7, fontName='Helvetica-Bold',
        textColor=colors.grey, spaceBefore=4
    )
    value_style = ParagraphStyle(
        'value', fontSize=10, fontName='Helvetica-Bold',
        textColor=colors.HexColor("#1a1a2e")
    )
    price_style = ParagraphStyle(
        'price', fontSize=16, fontName='Helvetica-Bold',
        alignment=1, textColor=colors.HexColor("#27ae60"), spaceBefore=4
    )
    footer_style = ParagraphStyle(
        'footer', fontSize=7, fontName='Helvetica',
        alignment=1, textColor=colors.grey
    )

    story = [
        Paragraph("🎬 CineStream", title_style),
        Paragraph("Official E-Ticket", subtitle_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a1a2e")),
        Spacer(1, 2*mm),

        Paragraph("MOVIE", label_style),
        Paragraph(booking_info['movie'], value_style),

        Paragraph("SCHEDULE", label_style),
        Paragraph(str(booking_info['schedule']), value_style),

        Paragraph("SEAT", label_style),
        Paragraph(
            f"{booking_info['seat']}  —  {booking_info.get('category', '').capitalize()}",
            value_style
        ),

        Paragraph("CUSTOMER", label_style),
        Paragraph(booking_info['customer'], value_style),

        Paragraph("TICKET ID", label_style),
        Paragraph(f"#{booking_info['ticket_id']}", value_style),

        Spacer(1, 2*mm),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a1a2e")),

        Paragraph(f"₱{booking_info['price']:.2f}", price_style),

        Spacer(1, 3*mm),

        # QR Code
        RLImage(qr_path, width=35*mm, height=35*mm),

        Spacer(1, 2*mm),
        Paragraph("Scan QR code at the entrance", footer_style),
        Paragraph(f"Issued by: {booking_info['booked_by']}", footer_style),
    ]

    doc.build(story)

    # Cleanup QR temp file
    try:
        os.unlink(qr_path)
    except Exception:
        pass

    return pdf_path


def open_ticket_pdf(pdf_path: str):
    """Opens the PDF with the default system viewer."""
    if sys.platform == "win32":
        os.startfile(pdf_path)
    elif sys.platform == "darwin":
        import subprocess
        subprocess.call(["open", pdf_path])
    else:
        import subprocess
        subprocess.call(["xdg-open", pdf_path])


def print_tickets_for_booking(booking_info_list: list, parent=None):
    """
    Shows a dialog asking to print tickets after booking.
    booking_info_list = list of booking_info dicts (one per seat)
    """
    # Create a custom-styled message box
    msg_box = QtWidgets.QMessageBox(parent)
    msg_box.setWindowTitle("Print E-Tickets")
    msg_box.setText(f"Booking confirmed for {len(booking_info_list)} seat(s)!\n\n"
                    f"Would you like to print the e-ticket(s) as PDF?")
    msg_box.setIcon(QtWidgets.QMessageBox.Icon.Question)
    msg_box.setStandardButtons(
        QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No
    )
    msg_box.setDefaultButton(QtWidgets.QMessageBox.StandardButton.Yes)

    # Apply cinematic dark theme to the message box
    msg_box.setStyleSheet("""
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
            min-width: 80px;
            font-family: 'Courier New', monospace;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #C8860A;
            color: #0D0D0D;
        }
        QPushButton:pressed {
            background-color: #8A5C00;
        }
    """)

    if msg_box.exec() == QtWidgets.QMessageBox.StandardButton.Yes:
        for info in booking_info_list:
            try:
                pdf_path = generate_ticket_pdf(info)
                open_ticket_pdf(pdf_path)
            except Exception as e:
                # Also style the error message box
                error_box = QtWidgets.QMessageBox(parent)
                error_box.setWindowTitle("PDF Error")
                error_box.setText(f"Could not generate ticket for seat {info.get('seat', '?')}: {e}")
                error_box.setIcon(QtWidgets.QMessageBox.Icon.Critical)
                error_box.setStandardButtons(QtWidgets.QMessageBox.StandardButton.Ok)
                error_box.setStyleSheet("""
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
                error_box.exec()