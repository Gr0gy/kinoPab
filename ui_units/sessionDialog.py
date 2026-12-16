import os
import sys

from PyQt6 import QtCore, QtGui
from PyQt6.QtWidgets import *

SEAT_COEFFICIENT = {
    "standard": 1.0,
    "vip": 1.5,
    "sofa": 1.3,
}

SEAT_NAMES = {
    "standard": "стандарт",
    "vip": "VIP",
    "sofa": "диван",
}


class SessionDialog(QDialog):
    def resource_path(self, relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_path, relative_path)

    def __init__(self, movie, db_conn, reserved_seats=None, parent=None):
        super().__init__(parent)
        self.setWindowIcon(QtGui.QIcon(self.resource_path("resources/icons/kinoPab.ico")))
        self.movie = movie
        self.db_conn = db_conn
        self.reserved_seats = reserved_seats or set()
        self.cart_item = None
        self.sessions = self.db_conn.get_sessions(movie["movie_id"])
        self.seats = []

        self.setWindowTitle(f"Сеансы — {movie['title']}")
        self.setMinimumWidth(560)

        main_l = QVBoxLayout(self)

        top = QHBoxLayout()
        poster = QLabel()
        pix = QtGui.QPixmap(self.resource_path(
            f"resources/images/{movie.get('poster_url') or 'default.jpg'}"
        ))
        if not pix.isNull():
            poster.setPixmap(pix.scaled(
                150, 200,
                QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                QtCore.Qt.TransformationMode.SmoothTransformation
            ))
        top.addWidget(poster)

        info = QVBoxLayout()
        title = QLabel(f"<h3>{movie['title']}</h3>")
        info.addWidget(title)
        info.addWidget(QLabel(f"Длительность: {movie['duration_min']} мин"))
        desc = QLabel(movie.get("description") or "")
        desc.setWordWrap(True)
        info.addWidget(desc)
        info.addStretch()
        top.addLayout(info)
        main_l.addLayout(top)

        form = QFormLayout()

        self.cb_session = QComboBox()
        for session in self.sessions:
            start = session["starts_at"].strftime("%d.%m.%Y %H:%M")
            self.cb_session.addItem(
                f"{start} | {session['cinema']}, {session['hall']} | "
                f"{float(session['base_price']):.0f} ₽",
                session,
            )
        self.cb_session.currentIndexChanged.connect(self.load_seats)
        form.addRow("Сеанс:", self.cb_session)

        self.cb_seat = QComboBox()
        self.cb_seat.currentIndexChanged.connect(self.update_price)
        form.addRow("Место:", self.cb_seat)

        main_l.addLayout(form)

        self.lbl_price = QLabel()
        self.lbl_price.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        font = self.lbl_price.font()
        font.setBold(True)
        self.lbl_price.setFont(font)
        main_l.addWidget(self.lbl_price)

        btns = QHBoxLayout()
        btns.addStretch()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)
        self.add_btn = QPushButton("Добавить в корзину")
        self.add_btn.clicked.connect(self.add_to_cart)
        btns.addWidget(cancel_btn)
        btns.addWidget(self.add_btn)
        main_l.addLayout(btns)

        self.load_seats()

    def load_seats(self):
        self.cb_seat.clear()
        self.seats = []
        session = self.cb_session.currentData()
        if not session:
            self.add_btn.setEnabled(False)
            self.lbl_price.setText("Нет доступных сеансов")
            return

        self.seats = [
            seat for seat in self.db_conn.get_free_seats(session["session_id"])
            if seat["seat_id"] not in self.reserved_seats
        ]

        base = float(session["base_price"])
        for seat in self.seats:
            price = base * SEAT_COEFFICIENT.get(seat["seat_type"], 1.0)
            self.cb_seat.addItem(
                f"Ряд {seat['row_number']}, место {seat['seat_number']} "
                f"({SEAT_NAMES.get(seat['seat_type'], seat['seat_type'])}) — "
                f"{price:.0f} ₽",
                seat,
            )

        self.add_btn.setEnabled(bool(self.seats))
        if not self.seats:
            self.lbl_price.setText("Свободных мест нет")
        self.update_price()

    def update_price(self):
        session = self.cb_session.currentData()
        seat = self.cb_seat.currentData()
        if not session or not seat:
            return
        price = float(session["base_price"]) * SEAT_COEFFICIENT.get(seat["seat_type"], 1.0)
        self.lbl_price.setText(f"Цена билета: {price:.2f} ₽")

    def add_to_cart(self):
        session = self.cb_session.currentData()
        seat = self.cb_seat.currentData()
        if not session or not seat:
            QMessageBox.warning(self, "Ошибка", "Выберите сеанс и место")
            return

        price = float(session["base_price"]) * SEAT_COEFFICIENT.get(seat["seat_type"], 1.0)
        self.cart_item = {
            "movie_id": self.movie["movie_id"],
            "movie_title": self.movie["title"],
            "session_id": session["session_id"],
            "starts_at": session["starts_at"],
            "cinema": session["cinema"],
            "hall": session["hall"],
            "seat_id": seat["seat_id"],
            "seat_label": f"Ряд {seat['row_number']}, место {seat['seat_number']}",
            "seat_type": seat["seat_type"],
            "price": price,
        }
        self.accept()
