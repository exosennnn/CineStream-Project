import os
import webbrowser
from PyQt6 import QtWidgets, uic, QtCore, QtGui
import database
from movie_details import MovieDetailsWindow

class NowShowingWindow(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        base_dir = os.path.dirname(__file__)
        ui_path = os.path.join(base_dir, "ui", "now_showing.ui")
        uic.loadUi(ui_path, self)
        self.setWindowTitle("CineStream | Now Showing & Coming Soon")

        # Ensure we have a trailer button
        if not hasattr(self, 'btnWatchTrailer'):
            self.btnWatchTrailer = QtWidgets.QPushButton("▶️ Watch Trailer")
            # ... add it to layout (same as before) ...

        self.btnViewDetails.clicked.connect(self.view_details)
        self.btnWatchTrailer.clicked.connect(self.watch_trailer)
        self.listNowShowing.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.listComingSoon.itemDoubleClicked.connect(self.on_item_double_clicked)

        self.load_movies()

    def load_movies(self):
        movies = database.fetch_all_movies_full()
        self.listNowShowing.clear()
        self.listComingSoon.clear()
        for m in movies:
            title = m['title']
            genre = m.get('genre', '')
            duration = m.get('duration', '')
            item_text = f"{title}\n{genre} | {duration} min"
            item = QtWidgets.QListWidgetItem(item_text)
            item.setData(QtCore.Qt.ItemDataRole.UserRole, m)
            poster_path = m.get('poster_path')
            if poster_path and os.path.exists(poster_path):
                pixmap = QtGui.QPixmap(poster_path)
                if not pixmap.isNull():
                    icon = QtGui.QIcon(pixmap.scaled(60, 80, QtCore.Qt.AspectRatioMode.KeepAspectRatio))
                    item.setIcon(icon)
            if m.get('status') == 'now_showing':
                self.listNowShowing.addItem(item)
            elif m.get('status') == 'coming_soon':
                self.listComingSoon.addItem(item)

    def get_selected_movie(self):
        current_tab = self.tabWidget.currentWidget()
        if current_tab == self.tabNowShowing:
            current_item = self.listNowShowing.currentItem()
        else:
            current_item = self.listComingSoon.currentItem()
        if current_item:
            return current_item.data(QtCore.Qt.ItemDataRole.UserRole)
        return None

    def on_item_double_clicked(self, item):
        self.view_details()

    def view_details(self):
        movie = self.get_selected_movie()
        if not movie:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a movie first.")
            return
        self.details_window = MovieDetailsWindow(movie['id'], self)
        self.details_window.show()

    def watch_trailer(self):
        movie = self.get_selected_movie()
        if not movie:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a movie first.")
            return
        trailer_url = movie.get('trailer_url')
        if trailer_url:
            if not trailer_url.startswith(('http://', 'https://')):
                trailer_url = 'https://' + trailer_url
            webbrowser.open(trailer_url)
        else:
            QtWidgets.QMessageBox.information(self, "Trailer", "No trailer available for this movie.")