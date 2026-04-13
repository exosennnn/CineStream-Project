import os
import shutil
import webbrowser
from PyQt6 import QtWidgets, uic, QtCore, QtGui
import database

class MovieDetailsWindow(QtWidgets.QMainWindow):
    def __init__(self, movie_id, parent=None):
        super().__init__(parent)
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "movie_details.ui")
        uic.loadUi(ui_path, self)
        self.movie_id = movie_id
        self.setWindowTitle("CineStream | Movie Details")
        self.trailer_url = None

        # Force dark table theme
        self.tableSchedules.setStyleSheet("""
            QTableWidget {
                background-color: #0D0D0D;
                alternate-background-color: #141414;
                color: #F5F0E8;
                gridline-color: #333330;
                selection-background-color: #C8860A;
                selection-color: #0D0D0D;
            }
            QHeaderView::section {
                background-color: #0D0D0D;
                color: #C8860A;
                border: none;
                border-right: 1px solid #333330;
                border-bottom: 2px solid #C8860A;
            }
        """)

        self.btnUploadPoster.clicked.connect(self.upload_poster)
        self.btnTrailer.clicked.connect(self.watch_trailer)

        # Right-click context menu on the trailer button to set/edit URL
        self.btnTrailer.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        self.btnTrailer.customContextMenuRequested.connect(self.trailer_context_menu)

        self.load_movie_details()
        self.load_schedules()

    def load_movie_details(self):
        movie = database.fetch_movie_full(self.movie_id)
        if not movie:
            return
        self.lblTitle.setText(movie['title'])
        self.lblGenre.setText(f"Genre: {movie.get('genre', 'N/A')}")
        self.lblDuration.setText(f"Duration: {movie.get('duration', 'N/A')} mins")
        self.lblReleaseDate.setText(f"Release: {movie.get('release_date', '---') or '---'}")
        self.lblDirector.setText(f"Director: {movie.get('director', 'N/A')}")
        self.lblCast.setText(f"Cast: {movie.get('cast_members', 'N/A')}")
        self.txtSynopsis.setPlainText(movie.get('description', 'No synopsis available.'))
        self.lblAgeRating.setText(movie.get('age_rating', 'G'))
        self.lblFormat.setText(movie.get('format', '2D'))
        status = movie.get('status', 'now_showing')
        self.lblStatus.setText("NOW SHOWING" if status == 'now_showing' else "COMING SOON")
        self.lblStatus.setStyleSheet(
            "background-color: #e74c3c; color: #F5F0E8; font-weight: bold; padding: 4px 8px; border-radius: 4px;"
            if status == 'now_showing'
            else
            "background-color: #f39c12; color: #0D0D0D; font-weight: bold; padding: 4px 8px; border-radius: 4px;"
        )

        # Trailer URL
        self.trailer_url = movie.get('trailer_url') or ''
        self._update_trailer_button()

        # Poster
        poster_path = movie.get('poster_path')
        if poster_path and os.path.exists(poster_path):
            pixmap = QtGui.QPixmap(poster_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(200, 280, QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                                       QtCore.Qt.TransformationMode.SmoothTransformation)
                self.lblPoster.setPixmap(scaled)
                self.lblPoster.setText("")
        else:
            self.lblPoster.setText("🎬")

    def _update_trailer_button(self):
        """Update trailer button appearance based on whether URL exists."""
        has_url = bool(self.trailer_url and self.trailer_url.strip())
        self.btnTrailer.setEnabled(True)

        if has_url:
            self.btnTrailer.setText("▶ WATCH TRAILER")
            self.btnTrailer.setToolTip(f"Click to watch trailer\nRight-click to change URL\n{self.trailer_url}")
            self.btnTrailer.setStyleSheet("""
                QPushButton {
                    background-color: #C8860A;
                    color: #0D0D0D;
                    border: none;
                    border-radius: 4px;
                    padding: 8px 20px;
                    font-family: 'Courier New';
                    font-weight: bold;
                    font-size: 13px;
                    letter-spacing: 1px;
                }
                QPushButton:hover {
                    background-color: #E09A0C;
                }
            """)
        else:
            self.btnTrailer.setText("▶ WATCH TRAILER  (No URL — Right-click to set)")
            self.btnTrailer.setToolTip("No trailer URL set.\nRight-click to add a trailer URL.")
            self.btnTrailer.setStyleSheet("""
                QPushButton {
                    background-color: #2a2a2a;
                    color: #888880;
                    border: 1px dashed #555550;
                    border-radius: 4px;
                    padding: 8px 20px;
                    font-family: 'Courier New';
                    font-weight: bold;
                    font-size: 12px;
                    letter-spacing: 1px;
                }
                QPushButton:hover {
                    background-color: #333330;
                    color: #C8860A;
                    border: 1px dashed #C8860A;
                }
            """)

    def load_schedules(self):
        schedules = database.fetch_schedules_for_movie(self.movie_id)
        self.tableSchedules.clearContents()
        self.tableSchedules.setRowCount(0)

        if not schedules:
            self.tableSchedules.setRowCount(1)
            msg_item = QtWidgets.QTableWidgetItem("No schedules available for this movie.")
            msg_item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            msg_item.setBackground(QtGui.QColor("#0D0D0D"))
            self.tableSchedules.setItem(0, 0, msg_item)
            self.tableSchedules.setSpan(0, 0, 1, self.tableSchedules.columnCount())
            return

        self.tableSchedules.setRowCount(len(schedules))
        for i, s in enumerate(schedules):
            self.tableSchedules.setItem(i, 0, QtWidgets.QTableWidgetItem(str(s['show_time'])))
            self.tableSchedules.setItem(i, 1, QtWidgets.QTableWidgetItem(s.get('hall_name', 'Hall 1')))
            self.tableSchedules.setItem(i, 2, QtWidgets.QTableWidgetItem(str(s.get('available_seats', 'N/A'))))
            self.tableSchedules.setItem(i, 3, QtWidgets.QTableWidgetItem('2D'))

        self.tableSchedules.resizeColumnsToContents()
        if self.tableSchedules.columnWidth(0) < 180:
            self.tableSchedules.setColumnWidth(0, 180)
        self.tableSchedules.horizontalHeader().setStretchLastSection(True)

    def upload_poster(self):
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Select Poster Image", "", "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if not file_path:
            return

        posters_dir = os.path.join(os.path.dirname(__file__), "posters")
        if not os.path.exists(posters_dir):
            os.makedirs(posters_dir)

        ext = os.path.splitext(file_path)[1]
        dest_path = os.path.join(posters_dir, f"movie_{self.movie_id}{ext}")

        try:
            shutil.copy2(file_path, dest_path)
            success = database.update_movie_poster(self.movie_id, dest_path)
            if success:
                self.load_movie_details()
                QtWidgets.QMessageBox.information(self, "Success", "Poster uploaded successfully!")
            else:
                QtWidgets.QMessageBox.warning(self, "Error", "Failed to update database.")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Could not save poster: {str(e)}")

    def watch_trailer(self):
        """Open trailer URL in browser. If no URL, prompt user to set one."""
        if self.trailer_url and self.trailer_url.strip():
            url = self.trailer_url.strip()
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            webbrowser.open(url)
        else:
            self.set_trailer_url()

    def trailer_context_menu(self, pos):
        menu = QtWidgets.QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1E1E1E;
                color: #F5F0E8;
                border: 1px solid #C8860A;
                font-family: 'Courier New';
            }
            QMenu::item:selected {
                background-color: #C8860A;
                color: #0D0D0D;
            }
        """)

        action_set = menu.addAction("🎬 Set / Change Trailer URL")
        action_set.triggered.connect(self.set_trailer_url)

        if self.trailer_url and self.trailer_url.strip():
            action_open = menu.addAction("▶ Open Trailer in Browser")
            action_open.triggered.connect(self.watch_trailer)

            action_clear = menu.addAction("✖ Clear Trailer URL")
            action_clear.triggered.connect(self.clear_trailer_url)

        menu.exec(self.btnTrailer.mapToGlobal(pos))

    def set_trailer_url(self):
        current = self.trailer_url or ''
        url, ok = QtWidgets.QInputDialog.getText(
            self,
            "Set Trailer URL",
            "Enter YouTube or trailer URL:",
            QtWidgets.QLineEdit.EchoMode.Normal,
            current
        )
        if ok and url.strip():
            url = url.strip()
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            success = database.update_movie_trailer_url(self.movie_id, url)
            if success:
                self.trailer_url = url
                self._update_trailer_button()
                QtWidgets.QMessageBox.information(self, "Saved", "Trailer URL saved successfully!")
            else:
                QtWidgets.QMessageBox.warning(self, "Error", "Failed to save trailer URL to database.")

    def clear_trailer_url(self):
        confirm = QtWidgets.QMessageBox.question(
            self, "Clear Trailer URL",
            "Are you sure you want to remove the trailer URL?",
            QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No
        )
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            database.update_movie_trailer_url(self.movie_id, None)
            self.trailer_url = ''
            self._update_trailer_button()