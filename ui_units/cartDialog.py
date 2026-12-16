from PyQt6.QtWidgets import *


class CartDialog(QDialog):
    def __init__(self, items, user_id, db_conn, parent=None):
        super().__init__(parent)
        self.items = items
        self.user_id = user_id
        self.db_conn = db_conn

        self.setWindowTitle("Корзина — kinoPab")
        self.resize(820, 420)

        main_l = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Фильм", "Кинотеатр / зал", "Сеанс", "Место", "Цена"]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        main_l.addWidget(self.table)

        bottom = QHBoxLayout()
        del_btn = QPushButton("Удалить выбранное")
        del_btn.clicked.connect(self.remove_selected)
        clear_btn = QPushButton("Очистить")
        clear_btn.clicked.connect(self.clear_cart)
        bottom.addWidget(del_btn)
        bottom.addWidget(clear_btn)
        bottom.addStretch()

        self.lbl_total = QLabel()
        font = self.lbl_total.font()
        font.setBold(True)
        font.setPointSize(font.pointSize() + 2)
        self.lbl_total.setFont(font)
        bottom.addWidget(self.lbl_total)

        checkout_btn = QPushButton("Оформить заказ")
        checkout_btn.clicked.connect(self.checkout)
        bottom.addWidget(checkout_btn)
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.reject)
        bottom.addWidget(close_btn)
        main_l.addLayout(bottom)

        self.refresh()

    def refresh(self):
        self.table.setRowCount(len(self.items))
        for row, item in enumerate(self.items):
            start = item["starts_at"].strftime("%d.%m.%Y %H:%M")
            values = [
                item["movie_title"],
                f"{item['cinema']}, {item['hall']}",
                start,
                item["seat_label"],
                f"{float(item['price']):.2f} ₽",
            ]
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(value))

        total = sum(float(item["price"]) for item in self.items)
        self.lbl_total.setText(f"Итого: {total:.2f} ₽")

    def remove_selected(self):
        rows = sorted({index.row() for index in self.table.selectedIndexes()}, reverse=True)
        for row in rows:
            del self.items[row]
        self.refresh()

    def clear_cart(self):
        self.items.clear()
        self.refresh()

    def checkout(self):
        if not self.items:
            QMessageBox.information(self, "Корзина", "Корзина пуста.")
            return

        try:
            order_ids = self.db_conn.create_order(self.user_id, self.items)
        except Exception as ex:
            QMessageBox.critical(
                self, "Ошибка",
                f"Не удалось оформить заказ:\n{ex}"
            )
            return

        numbers = ", ".join(f"№{order_id}" for order_id in order_ids)
        self.items.clear()
        self.refresh()
        QMessageBox.information(
            self, "Заказ оформлен",
            f"Оплата прошла успешно.\nНомер заказа: {numbers}"
        )
        self.accept()
