import os
from PyQt6 import QtWidgets, uic
import database
from movie_details import MovieDetailsWindow

class MovieManagerWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "movie_manager.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Movie Manager")
        self.selected_movie_id = None

        # Set a comfortable initial size (user can resize)
        self.resize(900, 700)

        # Ensure the left panel doesn't get too narrow
        if hasattr(self, 'frameForm'):
            self.frameForm.setMinimumWidth(280)

        # Connect signals
        self.btnSave.clicked.connect(self.save_movie)
        self.btnClear.clicked.connect(self.clear_form)
        self.btnDelete.clicked.connect(self.delete_movie)
        self.tableMovies.cellClicked.connect(self.load_movie_to_form)

        # Add extra fields
        self.setup_extra_fields()
        self.load_movies()

    def setup_extra_fields(self):
        """Add extra fields to the form layout before the button row."""
        layout = getattr(self, 'formLayout', None)
        if layout is None and hasattr(self, 'frameForm'):
            layout = self.frameForm.layout()
        if layout is None:
            layout = QtWidgets.QVBoxLayout(self.centralwidget)
            self.centralwidget.setLayout(layout)

        # Find the button row
        button_row_index = -1
        for i in range(layout.count()):
            item = layout.itemAt(i)
            if item and item.layout() and item.layout().objectName() == 'buttonRow':
                button_row_index = i
                break
        if button_row_index == -1:
            for i in range(layout.count()):
                item = layout.itemAt(i)
                if item and item.layout() and isinstance(item.layout(), QtWidgets.QHBoxLayout):
                    button_row_index = i
                    break
        if button_row_index == -1:
            button_row_index = layout.count()

        def line_edit(placeholder):
            le = QtWidgets.QLineEdit()
            le.setPlaceholderText(placeholder)
            le.setStyleSheet("""
                QLineEdit {
                    background-color: #1E1E1E;
                    color: #F5F0E8;
                    border: 1px solid #333330;
                    border-radius: 4px;
                    padding: 8px 12px;
                }
                QLineEdit:focus {
                    border: 1px solid #C8860A;
                }
            """)
            return le

        def combo_box(items):
            cb = QtWidgets.QComboBox()
            for item in items:
                cb.addItem(item)
            cb.setStyleSheet("""
                QComboBox {
                    background-color: #1E1E1E;
                    color: #F5F0E8;
                    border: 1px solid #333330;
                    border-radius: 4px;
                    padding: 5px;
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
                }
                QComboBox QAbstractItemView {
                    background-color: #1E1E1E;
                    color: #F5F0E8;
                    selection-background-color: #C8860A;
                    selection-color: #0D0D0D;
                    border: 1px solid #C8860A;
                }
            """)
            return cb

        def view_details_button():
            btn = QtWidgets.QPushButton("🎬 View Details")
            btn.clicked.connect(self.view_details)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1E1E1E;
                    color: #F5F0E8;
                    border: 1px solid #C8860A;
                    border-radius: 4px;
                    padding: 6px 12px;
                    font-family: 'Courier New';
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #C8860A;
                    color: #0D0D0D;
                }
            """)
            return btn

        fields = [
            (QtWidgets.QLabel("Director:"), line_edit("Director name..."), "txtDirector"),
            (QtWidgets.QLabel("Cast:"), line_edit("Actor1, Actor2, Actor3..."), "txtCast"),
            (QtWidgets.QLabel("Format:"), combo_box(["2D", "3D", "IMAX", "4DX", "Dolby"]), "cmbFormat"),
            (QtWidgets.QLabel("Age Rating:"), combo_box(["G", "PG", "PG-13", "R-13", "R-16", "R-18"]), "cmbAgeRating"),
            (QtWidgets.QLabel("Status:"), combo_box(["Now Showing", "Coming Soon"]), "cmbStatus"),
            (QtWidgets.QLabel("Trailer URL:"), line_edit("https://youtube.com/..."), "txtTrailerUrl"),
            (view_details_button(), None, "btnViewDetails"),
        ]

        for label, widget, attr_name in reversed(fields):
            layout.insertWidget(button_row_index, label)
            if widget:
                layout.insertWidget(button_row_index + 1, widget)
                setattr(self, attr_name, widget)

        if hasattr(self, 'cmbStatus'):
            self.cmbStatus.setItemData(0, "now_showing")
            self.cmbStatus.setItemData(1, "coming_soon")

    def load_movies(self):
        try:
            movies = database.fetch_all_movies_full()
        except Exception as e:
            self.show_error(f"Database error: {e}")
            return
        self.tableMovies.setRowCount(len(movies))
        for i, m in enumerate(movies):
            self.tableMovies.setItem(i, 0, QtWidgets.QTableWidgetItem(str(m['id'])))
            self.tableMovies.setItem(i, 1, QtWidgets.QTableWidgetItem(m['title']))
            self.tableMovies.setItem(i, 2, QtWidgets.QTableWidgetItem(m.get('genre', '') or ''))
            self.tableMovies.setItem(i, 3, QtWidgets.QTableWidgetItem(str(m.get('duration', '') or '')))
        header = self.tableMovies.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.Stretch)
        for i in range(4):
            if i != 1:
                header.setSectionResizeMode(i, QtWidgets.QHeaderView.ResizeMode.Interactive)

    def load_movie_to_form(self, row):
        self.selected_movie_id = int(self.tableMovies.item(row, 0).text())
        movie = database.fetch_movie_full(self.selected_movie_id)
        if not movie:
            return
        self.txtTitle.setText(movie['title'])
        self.txtGenre.setText(movie.get('genre', '') or '')
        self.spinDuration.setValue(int(movie.get('duration', 120) or 120))
        self.txtDescription.setPlainText(movie.get('description', '') or '')
        self.txtDirector.setText(movie.get('director', '') or '')
        self.txtCast.setText(movie.get('cast_members', '') or '')
        self.txtTrailerUrl.setText(movie.get('trailer_url', '') or '')
        fmt = movie.get('format', '2D') or '2D'
        idx = self.cmbFormat.findText(fmt)
        if idx >= 0:
            self.cmbFormat.setCurrentIndex(idx)
        age = movie.get('age_rating', 'G') or 'G'
        idx = self.cmbAgeRating.findText(age)
        if idx >= 0:
            self.cmbAgeRating.setCurrentIndex(idx)
        status = movie.get('status', 'now_showing') or 'now_showing'
        idx = self.cmbStatus.findData(status)
        if idx >= 0:
            self.cmbStatus.setCurrentIndex(idx)
        self.lblStatus.setText(f"✏️ Editing: {movie['title']}")
        self.lblStatus.setStyleSheet("color: blue;")

    def save_movie(self):
        title = self.txtTitle.text().strip()
        if not title:
            self.lblStatus.setText("❌ Title is required!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        data = {
            'title': title,
            'genre': self.txtGenre.text().strip(),
            'duration': self.spinDuration.value(),
            'description': self.txtDescription.toPlainText().strip(),
            'director': self.txtDirector.text().strip(),
            'cast_members': self.txtCast.text().strip(),
            'format': self.cmbFormat.currentText(),
            'age_rating': self.cmbAgeRating.currentText(),
            'status': self.cmbStatus.currentData(),
            'trailer_url': self.txtTrailerUrl.text().strip(),
        }
        try:
            if self.selected_movie_id:
                success = database.update_movie_full(self.selected_movie_id, data)
                msg = "✅ Movie updated!" if success else "❌ Failed to update."
            else:
                success = database.insert_movie_full(data)
                msg = "✅ Movie added!" if success else "❌ Failed to add."
            self.lblStatus.setText(msg)
            self.lblStatus.setStyleSheet("color: green;" if success else "color: red;")
            if success:
                self.load_movies()
                self.clear_form()
        except Exception as e:
            self.show_error(f"Error saving movie: {e}")

    def delete_movie(self):
        if not self.selected_movie_id:
            self.lblStatus.setText("❌ Select a movie first!")
            self.lblStatus.setStyleSheet("color: red;")
            return
        confirm = QtWidgets.QMessageBox.question(
            self, "Confirm Delete",
            f"Delete movie ID {self.selected_movie_id}?",
            QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No
        )
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            try:
                success = database.delete_movie(self.selected_movie_id)
                if success:
                    self.load_movies()
                    self.clear_form()
                    self.lblStatus.setText("✅ Deleted.")
                    self.lblStatus.setStyleSheet("color: green;")
                else:
                    self.lblStatus.setText("❌ Cannot delete — has schedules/bookings.")
                    self.lblStatus.setStyleSheet("color: red;")
            except Exception as e:
                self.show_error(f"Error deleting movie: {e}")

    def view_details(self):
        if not self.selected_movie_id:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Select a movie first!")
            return
        self.details_window = MovieDetailsWindow(self.selected_movie_id, self)
        self.details_window.show()

    def clear_form(self):
        self.selected_movie_id = None
        self.txtTitle.clear()
        self.txtGenre.clear()
        self.spinDuration.setValue(120)
        self.txtDescription.clear()
        self.txtDirector.clear()
        self.txtCast.clear()
        self.txtTrailerUrl.clear()
        self.cmbFormat.setCurrentIndex(0)
        self.cmbAgeRating.setCurrentIndex(0)
        self.cmbStatus.setCurrentIndex(0)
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