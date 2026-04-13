# themes.py - Cinematic Dark Theme with dialog styles

DARK_THEME = """
/* Main Window */
QMainWindow {
    background-color: #0D0D0D;
}
QToolTip {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    font-family: 'Courier New', monospace;
    font-size: 10px;
}

/* Labels */
QLabel {
    color: #F5F0E8;
}
QLabel#lblTitle {
    color: #F5F0E8;
    font-size: 28px;
    font-weight: bold;
    font-family: 'Georgia', 'Times New Roman', serif;
    letter-spacing: 8px;
}
QLabel#lblLoggedIn {
    color: #F5F0E8;
    font-size: 10px;
    font-family: 'Courier New', monospace;
    font-weight: bold;
}
QLabel#lblRoleBadge {
    color: #C8860A;
    font-size: 9px;
    font-family: 'Courier New', monospace;
    font-weight: bold;
    background-color: #2C2C2C;
    padding: 2px 8px;
    border-radius: 10px;
}
QLabel#lblTagline {
    color: #C8860A;
    font-size: 9px;
    font-family: 'Courier New', monospace;
    letter-spacing: 2px;
}
QLabel#lblCustomerLabel, QLabel#lblScheduleLabel {
    color: #888880;
    font-size: 9px;
    font-family: 'Courier New', monospace;
    letter-spacing: 2px;
}
QLabel#lblTicketManager, QLabel#lblSectionTitle {
    color: #F5F0E8;
    font-size: 12px;
    font-weight: bold;
    font-family: 'Courier New', monospace;
    letter-spacing: 3px;
}
QLabel#lblSeatCount {
    color: #C8860A;
    font-size: 11px;
    font-family: 'Courier New', monospace;
    font-weight: bold;
    padding: 8px;
    background-color: #1E1E1E;
    border-radius: 4px;
    border: 1px solid #C8860A;
}
QLabel#lblFilmStrip, QLabel#lblFilmStrip2 {
    color: #C8860A;
    font-size: 8px;
    font-family: 'Courier New', monospace;
    letter-spacing: 1px;
}

/* Frames */
QFrame#frameTopBar {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #1a0a00, stop:0.4 #2c1a00, stop:0.7 #1a0000, stop:1 #0d0d0d);
    border-bottom: 2px solid #C8860A;
}
QFrame#frameControl, QFrame#frameTicketTable, QFrame#frameButtons {
    background-color: #141414;
    border-radius: 8px;
}
QFrame#frameUserInfo {
    background-color: #1E1E1E;
    border: 1px solid #C8860A;
    border-radius: 20px;
}

/* Line Edits */
QLineEdit {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #333330;
    border-radius: 4px;
    padding: 10px 14px;
    font-family: 'Georgia', serif;
    font-size: 13px;
}
QLineEdit:focus {
    border: 1px solid #C8860A;
    background-color: #1A1A1A;
}
QLineEdit::placeholder {
    color: #555550;
}

/* Combo Box */
QComboBox {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #333330;
    border-radius: 4px;
    padding: 10px 14px;
    font-family: 'Georgia', serif;
    font-size: 13px;
}
QComboBox:hover {
    border: 1px solid #C8860A;
}
QComboBox::drop-down {
    border: none;
}
QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #C8860A;
    margin-right: 10px;
}
QComboBox QAbstractItemView {
    background-color: #1E1E1E;
    color: #F5F0E8;
    selection-background-color: #C8860A;
    selection-color: #0D0D0D;
    border: 1px solid #C8860A;
}

/* Checkboxes */
QCheckBox {
    color: #F5F0E8;
    font-family: 'Courier New', monospace;
    font-size: 10px;
    letter-spacing: 1px;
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

/* Buttons */
QPushButton {
    font-family: 'Courier New', monospace;
    border-radius: 4px;
}
QPushButton#btnOpenSeatMap, QPushButton#btnBookSelected {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #B87A00, stop:0.5 #C8860A, stop:1 #B87A00);
    color: #0D0D0D;
    border: none;
    font-weight: bold;
    letter-spacing: 1px;
}
QPushButton#btnOpenSeatMap:hover, QPushButton#btnBookSelected:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #D4950F, stop:0.5 #E0A020, stop:1 #D4950F);
}
QPushButton#btnLookupCustomer, QPushButton#btnRefresh, QPushButton#btnAuditLog, QPushButton#btnLogout {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
}
QPushButton#btnLookupCustomer:hover, QPushButton#btnRefresh:hover, QPushButton#btnAuditLog:hover, QPushButton#btnLogout:hover {
    background-color: #C8860A;
    color: #0D0D0D;
}
QPushButton#btnDelete {
    background-color: #1E1E1E;
    color: #E05A5A;
    border: 1px solid #E05A5A;
}
QPushButton#btnDelete:hover {
    background-color: #E05A5A;
    color: #0D0D0D;
}
QPushButton#btnManageMovies, QPushButton#btnManageSchedules,
QPushButton#btnManageCustomers, QPushButton#btnSalesReport,
QPushButton#btnManagePromos, QPushButton#btnNowShowing,
QPushButton#btnManageHalls, QPushButton#btnPricing,
QPushButton#btnAdminReports {
    background-color: transparent;
    color: #F5F0E8;
    border: 1px solid #333330;
}
QPushButton#btnManageMovies:hover, QPushButton#btnManageSchedules:hover,
QPushButton#btnManageCustomers:hover, QPushButton#btnSalesReport:hover,
QPushButton#btnManagePromos:hover, QPushButton#btnNowShowing:hover,
QPushButton#btnManageHalls:hover, QPushButton#btnPricing:hover,
QPushButton#btnAdminReports:hover {
    border-color: #C8860A;
    color: #C8860A;
}

/* Table Widget */
QTableWidget {
    background-color: #0D0D0D;
    alternate-background-color: #141414;
    color: #F5F0E8;
    gridline-color: #333330;
    border: 1px solid #333330;
    border-radius: 4px;
    font-family: 'Georgia', serif;
    font-size: 12px;
    selection-background-color: #C8860A;
    selection-color: #0D0D0D;
}
QTableWidget::item {
    padding: 10px;
}
QTableWidget::item:selected {
    background-color: #C8860A;
    color: #0D0D0D;
}
QHeaderView::section {
    background-color: #0D0D0D;
    color: #C8860A;
    padding: 10px;
    border: none;
    border-right: 1px solid #333330;
    border-bottom: 2px solid #C8860A;
    font-family: 'Courier New', monospace;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
}

/* Scrollbars */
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

/* Message Box and Input Dialog */
QMessageBox {
    background-color: #0D0D0D;
    color: #F5F0E8;
}
QMessageBox QLabel {
    color: #F5F0E8;
}
QMessageBox QPushButton {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    border-radius: 4px;
    padding: 5px 12px;
    min-width: 80px;
}
QMessageBox QPushButton:hover {
    background-color: #C8860A;
    color: #0D0D0D;
}
QInputDialog {
    background-color: #0D0D0D;
    color: #F5F0E8;
}
QInputDialog QLabel {
    color: #F5F0E8;
}
QInputDialog QLineEdit {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    border-radius: 4px;
    padding: 5px;
}
QInputDialog QPushButton {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    border-radius: 4px;
    padding: 5px 12px;
}
QInputDialog QPushButton:hover {
    background-color: #C8860A;
    color: #0D0D0D;
}
"""

# Light theme (kept for completeness, not used)
LIGHT_THEME = """
/* ... (you can keep the light theme, but it won't be used) */
"""

# Login theme (unchanged)
DARK_CINEMA_THEME = """
QMainWindow {
    background-color: #0D0D0D;
}
QToolTip {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    font-family: 'Courier New', monospace;
    font-size: 10px;
}
QMessageBox {
    background-color: #0D0D0D;
    color: #F5F0E8;
}
QMessageBox QLabel {
    color: #F5F0E8;
}
QMessageBox QPushButton {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    border-radius: 4px;
    padding: 5px 12px;
    min-width: 80px;
}
QMessageBox QPushButton:hover {
    background-color: #C8860A;
    color: #0D0D0D;
}
QInputDialog {
    background-color: #0D0D0D;
    color: #F5F0E8;
}
QInputDialog QLabel {
    color: #F5F0E8;
}
QInputDialog QLineEdit {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    border-radius: 4px;
    padding: 5px;
}
QInputDialog QPushButton {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    border-radius: 4px;
    padding: 5px 12px;
}
QInputDialog QPushButton:hover {
    background-color: #C8860A;
    color: #0D0D0D;
}
"""