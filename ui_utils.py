from PyQt6 import QtWidgets

def style_dialog(dialog):
    """Apply the global application style sheet to a dialog."""
    app = QtWidgets.QApplication.instance()
    if app and app.styleSheet():
        dialog.setStyleSheet(app.styleSheet())
    return dialog