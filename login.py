import sys
import os
import warnings
from PyQt6 import QtWidgets, QtCore, uic
import database

warnings.filterwarnings("ignore", category=DeprecationWarning)

DARK_CINEMA_THEME = """
QMainWindow {
    background-color: #0D0D0D;
}
QToolTip {
    background-color: #1E1E1E;
    color: #F5F0E8;
    border: 1px solid #C8860A;
    font-family: 'Courier New', monospace;
    font-size: 11px;
}
"""

class LoginWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "login_window.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Login")

        self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
        self.centralwidget.setGraphicsEffect(self._opacity_effect)
        self._fade_anim = QtCore.QPropertyAnimation(self._opacity_effect, b"opacity")
        self._fade_anim.setDuration(600)
        self._fade_anim.setStartValue(0.0)
        self._fade_anim.setEndValue(1.0)
        self._fade_anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._fade_anim.start()

        self._btn_anim = QtCore.QPropertyAnimation(self.btnLogin, b"geometry")
        self._btn_anim.setDuration(80)
        self._btn_anim.setEasingCurve(QtCore.QEasingCurve.Type.InOutSine)

        self.btnLogin.clicked.connect(self.handle_login)
        self.txtPassword.returnPressed.connect(self.handle_login)
        self.txtUsername.returnPressed.connect(self.handle_login)

        if hasattr(self, 'btnGuest'):
            self.btnGuest.clicked.connect(self.open_guest_view)
        if hasattr(self, 'btnForgotPassword'):
            self.btnForgotPassword.clicked.connect(self.forgot_password)
        if hasattr(self, 'btnSignup'):
            self.btnSignup.clicked.connect(self.open_signup)

        self.txtUsername.textChanged.connect(self._clear_error)
        self.txtPassword.textChanged.connect(self._clear_error)

        self.main_window = None

    def _clear_error(self):
        self.lblError.setText("")

    def _shake_widget(self, widget):
        original = widget.geometry()
        anim = QtCore.QPropertyAnimation(widget, b"geometry")
        anim.setDuration(350)
        anim.setLoopCount(1)
        offsets = [0, -8, 8, -6, 6, -4, 4, -2, 2, 0]
        anim.setKeyValues([(i / (len(offsets)-1),
                            QtCore.QRect(original.x()+offsets[i], original.y(),
                                         original.width(), original.height()))
                           for i in range(len(offsets))])
        self._shake_anim = anim
        anim.start()

    def handle_login(self):
        username = self.txtUsername.text().strip()
        password = self.txtPassword.text().strip()
        if not username or not password:
            self.lblError.setText("⚠ Please enter both username and password.")
            self._shake_widget(self.frameForm)
            return
        user = database.login_user(username, password)
        if user:
            self.lblError.setText("")
            self._open_main_with_fade(user)
        else:
            self.lblError.setText("✕ Invalid username or password.")
            self.txtPassword.clear()
            self._shake_widget(self.frameForm)

    def _open_main_with_fade(self, user):
        fade_out = QtCore.QPropertyAnimation(self._opacity_effect, b"opacity")
        fade_out.setDuration(400)
        fade_out.setStartValue(1.0)
        fade_out.setEndValue(0.0)
        fade_out.setEasingCurve(QtCore.QEasingCurve.Type.InCubic)
        fade_out.finished.connect(lambda: self.open_main(user))
        self._fade_out = fade_out
        fade_out.start()

    def open_main(self, user):
        role = user.get('role', '').lower()
        if role in ('admin', 'cashier'):
            from main import CineStreamApp
            self.main_window = CineStreamApp(user)
            self.main_window.show()
            self.close()
        else:
            self._open_customer_view(user)

    def open_guest_view(self):
        self._open_customer_view(None)

    def _open_customer_view(self, user=None):
        try:
            from customer_view import CustomerViewWindow
            self.customer_window = CustomerViewWindow(user)
            self.customer_window.show()
            self.close()
        except Exception as e:
            import traceback
            traceback.print_exc()
            QtWidgets.QMessageBox.critical(self, "Error", f"Could not open customer view:\n{str(e)}")

    def open_signup(self):
        """Open the Sign Up window."""
        fade_out = QtCore.QPropertyAnimation(self._opacity_effect, b"opacity")
        fade_out.setDuration(300)
        fade_out.setStartValue(1.0)
        fade_out.setEndValue(0.0)
        fade_out.setEasingCurve(QtCore.QEasingCurve.Type.InCubic)
        fade_out.finished.connect(self._show_signup)
        self._fade_out_signup = fade_out
        fade_out.start()

    def _show_signup(self):
        try:
            from signup_window import SignupWindow
            self.signup_window = SignupWindow(parent_login=self)
            self.signup_window.show()
            self.hide()
        except Exception as e:
            import traceback
            traceback.print_exc()
            QtWidgets.QMessageBox.critical(self, "Error", f"Could not open sign up:\n{str(e)}")

    def forgot_password(self):
        email, ok = QtWidgets.QInputDialog.getText(
            self, "Reset Password",
            "Enter your email address or username:"
        )
        if not ok or not email:
            return
        user = database.fetch_user_by_username_or_email(email)
        if not user:
            QtWidgets.QMessageBox.warning(self, "Not Found",
                "No user found with that username or email.")
            return
        new_pass, ok = QtWidgets.QInputDialog.getText(
            self, "New Password",
            "Enter new password:",
            QtWidgets.QLineEdit.EchoMode.Password
        )
        if not ok or not new_pass:
            return
        confirm, ok = QtWidgets.QInputDialog.getText(
            self, "Confirm Password",
            "Confirm new password:",
            QtWidgets.QLineEdit.EchoMode.Password
        )
        if not ok or new_pass != confirm:
            QtWidgets.QMessageBox.warning(self, "Error", "Passwords do not match.")
            return
        if database.update_user_password(user['id'], new_pass):
            QtWidgets.QMessageBox.information(self, "Success",
                "Password changed successfully. You can now log in with your new password.")
        else:
            QtWidgets.QMessageBox.critical(self, "Error", "Failed to update password.")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(DARK_CINEMA_THEME)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())