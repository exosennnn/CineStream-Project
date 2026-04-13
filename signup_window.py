import os
import re
import warnings
from PyQt6 import QtWidgets, QtCore, uic
import database

warnings.filterwarnings("ignore", category=DeprecationWarning)


class SignupWindow(QtWidgets.QMainWindow):
    def __init__(self, parent_login=None):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "sign_up.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Create Account")

        self.parent_login = parent_login

        # --- Fade-in animation ---
        self._opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
        self.centralwidget.setGraphicsEffect(self._opacity_effect)
        self._fade_anim = QtCore.QPropertyAnimation(self._opacity_effect, b"opacity")
        self._fade_anim.setDuration(600)
        self._fade_anim.setStartValue(0.0)
        self._fade_anim.setEndValue(1.0)
        self._fade_anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._fade_anim.start()

        # --- Connect signals ---
        self.btnSignup.clicked.connect(self.handle_signup)
        self.btnBackToLogin.clicked.connect(self.go_back_to_login)

        self.txtConfirmPassword.returnPressed.connect(self.handle_signup)

        # Clear error on any field change
        for field in [self.txtFullName, self.txtEmail, self.txtUsername,
                      self.txtPassword, self.txtConfirmPassword, self.txtContact]:
            field.textChanged.connect(self._clear_error)

    def _clear_error(self):
        self.lblError.setText("")

    def _shake_widget(self, widget):
        original = widget.geometry()
        anim = QtCore.QPropertyAnimation(widget, b"geometry")
        anim.setDuration(350)
        anim.setLoopCount(1)
        offsets = [0, -8, 8, -6, 6, -4, 4, -2, 2, 0]
        anim.setKeyValues([
            (i / (len(offsets) - 1),
             QtCore.QRect(original.x() + offsets[i], original.y(),
                          original.width(), original.height()))
            for i in range(len(offsets))
        ])
        self._shake_anim = anim
        anim.start()

    def _show_error(self, message):
        self.lblError.setText(message)
        self._shake_widget(self.frameForm)

    def handle_signup(self):
        full_name = self.txtFullName.text().strip()
        email = self.txtEmail.text().strip()
        username = self.txtUsername.text().strip()
        password = self.txtPassword.text().strip()
        confirm = self.txtConfirmPassword.text().strip()
        contact = self.txtContact.text().strip()

        # --- Validation ---
        if not all([full_name, email, username, password, confirm]):
            self._show_error("⚠ Please fill in all required fields.")
            return

        if len(username) < 3:
            self._show_error("⚠ Username must be at least 3 characters.")
            return

        if not re.match(r'^[\w.-]+@[\w.-]+\.\w{2,}$', email):
            self._show_error("⚠ Please enter a valid email address.")
            return

        if len(password) < 6:
            self._show_error("⚠ Password must be at least 6 characters.")
            return

        if password != confirm:
            self._show_error("✕ Passwords do not match.")
            self.txtPassword.clear()
            self.txtConfirmPassword.clear()
            return

        # --- Check duplicates ---
        if database.username_exists(username):
            self._show_error("✕ Username is already taken.")
            return

        if database.email_exists(email):
            self._show_error("✕ Email is already registered.")
            return

        # --- Register user ---
        success = database.register_user(
            username=username,
            password=password,
            email=email,
            full_name=full_name,
            contact=contact
        )

        if success:
            QtWidgets.QMessageBox.information(
                self,
                "Account Created",
                f"Welcome to CineStream, {full_name}!\n\nYour account has been created successfully.\nYou can now sign in with your credentials."
            )
            self.go_back_to_login()
        else:
            self._show_error("✕ Registration failed. Please try again.")

    def go_back_to_login(self):
        fade_out = QtCore.QPropertyAnimation(self._opacity_effect, b"opacity")
        fade_out.setDuration(300)
        fade_out.setStartValue(1.0)
        fade_out.setEndValue(0.0)
        fade_out.setEasingCurve(QtCore.QEasingCurve.Type.InCubic)
        fade_out.finished.connect(self._show_login)
        self._fade_out = fade_out
        fade_out.start()

    def _show_login(self):
        if self.parent_login:
            self.parent_login.txtUsername.clear()
            self.parent_login.txtPassword.clear()
            self.parent_login.lblError.setText("")
            self.parent_login._opacity_effect.setOpacity(0.0)
            self.parent_login._fade_anim.stop()
            self.parent_login._fade_anim.setStartValue(0.0)
            self.parent_login._fade_anim.setEndValue(1.0)
            self.parent_login.show()
            self.parent_login._fade_anim.start()
        self.close()