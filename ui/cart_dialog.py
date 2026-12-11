from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QSpinBox, QMessageBox,
    QWidget, QHeaderView
)

from db import fetch_one, execute


class CartDialog(QDialog):
    def __init__(self, cart: list, user: dict | None, parent=None):
        super().__init__(parent)
        self.cart = cart
        self.user = user
        self.setWindowTitle("Корзина")
        self.resize(820, 420)

        root = QVBoxLayout(self)

        header = QLabel("Корзина")
        f = header.font()
        f.setBold(True)
        f.setPointSize(f.pointSize() + 2)
        header.setFont(f)
        root.addWidget(header)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Фильм", "Кинотеатр", "Сеанс", "Ряд", "Место",
            "Цена за 1", "Количество"
        ])
        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        root.addWidget(self.table, stretch=1)

        self.lbl_total = QLabel()
        self.lbl_total.setAlignment(Qt.AlignmentFlag.AlignRight)
        tf = self.lbl_total.font()
        tf.setBold(True)
        self.lbl_total.setFont(tf)
        root.addWidget(self.lbl_total)

        btns = QHBoxLayout()
        btn_remove = QPushButton("Удалить выбранное")
        btn_remove.clicked.connect(self._remove_selected)
        btn_clear = QPushButton("Очистить корзину")
        btn_clear.clicked.connect(self._clear)
        btns.addWidget(btn_remove)
        btns.addWidget(btn_clear)
        btns.addStretch()

        btn_close = QPushButton("Закрыть")
        btn_close.clicked.connect(self.reject)
        self.btn_checkout = QPushButton("Оформить заказ")
        self.btn_checkout.clicked.connect(self._checkout)
        btns.addWidget(btn_close)
        btns.addWidget(self.btn_checkout)
        root.addLayout(btns)

        self._refresh()

    # ---------- отрисовка ----------
    def _refresh(self):
        self.table.setRowCount(0)
        for row_idx, item in enumerate(self.cart):
            self.table.insertRow(row_idx)

            self.table.setItem(row_idx, 0, QTableWidgetItem(item["movie_title"]))
            self.table.setItem(row_idx, 1, QTableWidgetItem(item["cinema_name"]))
            self.table.setItem(
                row_idx, 2,
                QTableWidgetItem(f"{item['session_date']} {item['session_time']}")
            )
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(item["row_num"])))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(item["seat_num"])))
            self.table.setItem(
                row_idx, 5,
                QTableWidgetItem(f"{item['unit_price']:.2f}")
            )

            spin = QSpinBox()
            spin.setRange(1, 10)
            spin.setValue(item["count"])
            spin.valueChanged.connect(
                lambda value, r=row_idx: self._change_count(r, value)
            )
            self.table.setCellWidget(row_idx, 6, spin)

        total = sum(item["unit_price"] * item["count"] for item in self.cart)
        self.lbl_total.setText(f"Итого: {total:.2f} руб.")
        self.btn_checkout.setEnabled(bool(self.cart))

    # ---------- действия ----------
    def _change_count(self, row_idx, value):
        if 0 <= row_idx < len(self.cart):
            self.cart[row_idx]["count"] = value
            self.cart[row_idx]["total"] = (
                self.cart[row_idx]["unit_price"] * value
            )
            total = sum(i["unit_price"] * i["count"] for i in self.cart)
            self.lbl_total.setText(f"Итого: {total:.2f} руб.")

    def _remove_selected(self):
        rows = sorted(
            {index.row() for index in self.table.selectedIndexes()},
            reverse=True
        )
        if not rows:
            QMessageBox.information(self, "Корзина", "Выберите строку для удаления.")
            return
        for r in rows:
            if 0 <= r < len(self.cart):
                self.cart.pop(r)
        self._refresh()

    def _clear(self):
        if not self.cart:
            return
        if QMessageBox.question(
            self, "Очистка", "Удалить все позиции из корзины?"
        ) == QMessageBox.StandardButton.Yes:
            self.cart.clear()
            self._refresh()

    def _checkout(self):
        if not self.user:
            QMessageBox.warning(self, "Авторизация",
                                "Сначала войдите в личный кабинет.")
            return
        if not self.cart:
            QMessageBox.information(self, "Корзина", "Корзина пуста.")
            return

        # Проверяем занятость мест по всем позициям
        for item in self.cart:
            busy = fetch_one(
                "SELECT 1 FROM tickets "
                "WHERE session_id=%s AND row_num=%s AND seat_num=%s",
                (item["session_id"], item["row_num"], item["seat_num"])
            )
            if busy:
                QMessageBox.warning(
                    self, "Место занято",
                    f"Фильм: {item['movie_title']}\n"
                    f"Сеанс: {item['session_date']} {item['session_time']}\n"
                    f"Ряд {item['row_num']}, место {item['seat_num']} уже продано."
                )
                return

        # Записываем билеты
        total_sum = 0.0
        saved = 0
        try:
            for item in self.cart:
                for _ in range(item["count"]):
                    execute(
                        "INSERT INTO tickets "
                        "(session_id, user_id, row_num, seat_num, ticket_type, price) "
                        "VALUES (%s, %s, %s, %s, %s, %s)",
                        (item["session_id"], self.user["id"],
                         item["row_num"], item["seat_num"],
                         item["ticket_type"], item["unit_price"])
                    )
                    total_sum += item["unit_price"]
                    saved += 1
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))
            return

        QMessageBox.information(
            self, "Заказ оформлен",
            f"Билетов куплено: {saved}\n"
            f"Сумма: {total_sum:.2f} руб."
        )
        self.cart.clear()
        self.accept()