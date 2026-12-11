from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QMessageBox, QDialog, QPushButton
)

from db import fetch_all
from ui.movie_card import MovieCard
from ui.session_dialog import SessionDialog
from ui.auth_dialog import AuthDialog
from ui.cart_dialog import CartDialog


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.user = None
        self.cart = []
        self.setWindowTitle("Кинопаб - билеты в кинотеатры Москвы")
        self.resize(1000, 720)

        self._build_menu()
        self._build_ui()
        self._load_movies()

    def _build_menu(self):
        menubar = self.menuBar()

        user_menu = menubar.addMenu("Пользователь")
        self.act_login = QAction("Войти", self)
        self.act_login.triggered.connect(self._login)
        user_menu.addAction(self.act_login)

        self.act_logout = QAction("Выйти", self)
        self.act_logout.triggered.connect(self._logout)
        self.act_logout.setEnabled(False)
        user_menu.addAction(self.act_logout)

        cart_menu = menubar.addMenu("Корзина")
        act_open_cart = QAction("Открыть корзину", self)
        act_open_cart.triggered.connect(self._open_cart)
        cart_menu.addAction(act_open_cart)

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        top = QHBoxLayout()
        header = QLabel("Афиша Москвы")
        hf = header.font()
        hf.setBold(True)
        hf.setPointSize(hf.pointSize() + 4)
        header.setFont(hf)
        top.addWidget(header)
        top.addStretch()

        self.btn_cart = QPushButton("Корзина (0)")
        self.btn_cart.clicked.connect(self._open_cart)
        top.addWidget(self.btn_cart)
        root.addLayout(top)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self.cards_container = QWidget()
        self.cards_layout = QHBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(10, 10, 10, 10)
        self.cards_layout.setSpacing(16)
        self.cards_layout.addStretch()
        scroll.setWidget(self.cards_container)
        root.addWidget(scroll, stretch=1)

        self.status = self.statusBar()
        self.status.showMessage("Готово. Войдите, чтобы оформить заказ.")

    def _load_movies(self):
        movies = fetch_all("SELECT * FROM movies ORDER BY id")

        prices = fetch_all(
            "SELECT movie_id, MIN(base_price) AS min_price "
            "FROM sessions GROUP BY movie_id"
        )
        price_map = {p["movie_id"]: float(p["min_price"]) for p in prices}

        for m in movies:
            card = MovieCard(m, price_map.get(m["id"], 0.0))
            card.buy_clicked.connect(self._open_sessions)
            self.cards_layout.insertWidget(self.cards_layout.count() - 1, card)

    def _update_cart_button(self):
        self.btn_cart.setText(f"Корзина ({len(self.cart)})")

    def _login(self):
        dlg = AuthDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.user = dlg.user
            self.status.showMessage(
                f"Вы вошли как {self.user['full_name'] or self.user['login']}"
            )
            self.act_login.setEnabled(False)
            self.act_logout.setEnabled(True)

    def _logout(self):
        self.user = None
        self.act_login.setEnabled(True)
        self.act_logout.setEnabled(False)
        self.status.showMessage("Вы вышли из системы.")

    def _open_sessions(self, movie: dict):
        dlg = SessionDialog(movie, self)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.cart_item:
            self.cart.append(dlg.cart_item)
            self._update_cart_button()
            self.status.showMessage(
                f"Добавлено в корзину: {dlg.cart_item['movie_title']}"
            )

    def _open_cart(self):
        if not self.cart:
            QMessageBox.information(self, "Корзина", "Корзина пуста.")
            return
        dlg = CartDialog(self.cart, self.user, self)
        dlg.exec()
        # корзина могла быть очищена после оформления
        self._update_cart_button()