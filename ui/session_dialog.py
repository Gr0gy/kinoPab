from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QSpinBox, QPushButton, QMessageBox, QGroupBox, QFormLayout
)

from db import fetch_all


class SessionDialog(QDialog):
    def __init__(self, movie: dict, parent=None):
        super().__init__(parent)
        self.movie = movie
        self.cart_item = None
        self.setWindowTitle(f"Сеансы: {movie['title']}")
        self.setMinimumWidth(520)

        self.sessions = fetch_all(
            """
            SELECT s.id, s.session_date, s.session_time, s.hall, s.base_price,
                   c.name AS cinema_name, c.address, c.metro
            FROM sessions s
            JOIN cinemas c ON c.id = s.cinema_id
            WHERE s.movie_id = %s
            ORDER BY s.session_date, s.session_time
            """,
            (movie["id"],)
        )

        self._build_ui()
        self._recalc()

    def _build_ui(self):
        root = QVBoxLayout(self)

        title = QLabel(self.movie["title"])
        f = title.font()
        f.setBold(True)
        title.setFont(f)
        root.addWidget(title)

        form_box = QGroupBox("Параметры заказа")
        form = QFormLayout(form_box)

        self.cb_session = QComboBox()
        for s in self.sessions:
            self.cb_session.addItem(
                f"{s['session_date']}  {s['session_time']}  |  "
                f"{s['cinema_name']} ({s['hall']})  -  {float(s['base_price']):.0f} руб.",
                s
            )
        self.cb_session.currentIndexChanged.connect(self._recalc)
        form.addRow("Сеанс:", self.cb_session)

        self.sp_count = QSpinBox()
        self.sp_count.setRange(1, 10)
        self.sp_count.setValue(1)
        self.sp_count.valueChanged.connect(self._recalc)
        form.addRow("Количество билетов:", self.sp_count)

        self.cb_type = QComboBox()
        self.cb_type.addItem("Стандартный (x1.0)", 1.0)
        self.cb_type.addItem("Студенческий (x0.7)", 0.7)
        self.cb_type.addItem("VIP-место (x1.5)", 1.5)
        self.cb_type.currentIndexChanged.connect(self._recalc)
        form.addRow("Тип билета:", self.cb_type)

        row_layout = QHBoxLayout()
        self.sp_row = QSpinBox();  self.sp_row.setRange(1, 20)
        self.sp_seat = QSpinBox(); self.sp_seat.setRange(1, 30)
        self.sp_row.valueChanged.connect(self._recalc)
        self.sp_seat.valueChanged.connect(self._recalc)
        row_layout.addWidget(QLabel("Ряд:"))
        row_layout.addWidget(self.sp_row)
        row_layout.addWidget(QLabel("Место:"))
        row_layout.addWidget(self.sp_seat)
        row_layout.addStretch()
        form.addRow("Места:", row_layout)

        root.addWidget(form_box)

        self.lbl_total = QLabel()
        self.lbl_total.setAlignment(Qt.AlignmentFlag.AlignRight)
        tf = self.lbl_total.font()
        tf.setBold(True)
        self.lbl_total.setFont(tf)
        root.addWidget(self.lbl_total)

        btns = QHBoxLayout()
        btns.addStretch()
        self.btn_add = QPushButton("Добавить в корзину")
        self.btn_add.clicked.connect(self._on_add)
        btn_cancel = QPushButton("Отмена")
        btn_cancel.clicked.connect(self.reject)
        btns.addWidget(btn_cancel)
        btns.addWidget(self.btn_add)
        root.addLayout(btns)

    def _recalc(self):
        if not self.sessions:
            self.lbl_total.setText("Нет доступных сеансов")
            self.btn_add.setEnabled(False)
            return
        session = self.cb_session.currentData()
        base = float(session["base_price"])
        k = float(self.cb_type.currentData())
        total = base * k * self.sp_count.value()
        self.lbl_total.setText(f"Итого: {total:.2f} руб.")
        self.btn_add.setEnabled(True)

    def _on_add(self):
        if not self.sessions:
            QMessageBox.warning(self, "Ошибка", "Нет доступных сеансов.")
            return

        session = self.cb_session.currentData()
        base = float(session["base_price"])
        k = float(self.cb_type.currentData())
        price = base * k
        count = self.sp_count.value()
        ticket_type = self.cb_type.currentText().split(" ")[0].lower()

        self.cart_item = {
            "movie_id": self.movie["id"],
            "movie_title": self.movie["title"],
            "session_id": session["id"],
            "session_date": str(session["session_date"]),
            "session_time": str(session["session_time"]),
            "cinema_name": session["cinema_name"],
            "hall": session["hall"],
            "row_num": self.sp_row.value(),
            "seat_num": self.sp_seat.value(),
            "ticket_type": ticket_type,
            "unit_price": price,
            "count": count,
            "total": price * count,
        }
        self.accept()