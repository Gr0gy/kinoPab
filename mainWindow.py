import os
import sys

from PyQt6 import QtCore, QtGui
from PyQt6.QtWidgets import *

from db_units.qwer_plpgsql import QwerysSql
from ui_units.mainWidget import MainWidget
from ui_units.authDialog import AuthDialog
from ui_units.passEditDialog import PassEditDialog
from ui_units.sessionDialog import SessionDialog
from ui_units.cartDialog import CartDialog


class MainWindow(QMainWindow):
    PER_PAGE = 5

    def __init__(self, user_id=0):
        super().__init__()
        self.setWindowTitle("kinoPab — билеты в кинотеатры Москвы")
        self.setWindowIcon(QtGui.QIcon(self.resource_path("resources/icons/kinoPab.ico")))
        self.resize(1000, 650)
        self.user_id = user_id
        self.cart = []

        self.main_widget = MainWidget()
        self.setCentralWidget(self.main_widget)

        self.db_conn = QwerysSql()
        self.data = self.db_conn.get_films()
        self.show_films()

        # Сигналы
        self.main_widget.enter_btn.clicked.connect(self.entry_win)
        self.main_widget.btn_cart.clicked.connect(self.open_cart)
        self.main_widget.act_about.triggered.connect(self.about_user_triggered)
        self.main_widget.act_catalog.triggered.connect(self.catalog_triggered)
        self.main_widget.act_logout.triggered.connect(self.logout_triggered)
        self.main_widget.back_btn.clicked.connect(self.prev_page)
        self.main_widget.next_btn.clicked.connect(self.next_page)

        self.main_widget.wid_about_user.edit_btn.clicked.connect(self.enable_edit)
        self.main_widget.wid_about_user.save_btn.clicked.connect(self.save_user)
        self.main_widget.wid_about_user.pass_btn.clicked.connect(self.change_password)

    def resource_path(self, relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_path, relative_path)

    # Каталог
    def show_films(self):
        self.pages = [
            self.data[i:i + self.PER_PAGE]
            for i in range(0, len(self.data), self.PER_PAGE)
        ] or [[]]

        for movies in self.pages:
            page = QWidget()
            page_l = QVBoxLayout(page)
            page_l.setContentsMargins(6, 6, 6, 6)
            page_l.setSpacing(5)

            for movie in movies:
                page_l.addWidget(self.build_movie_card(movie))

            page_l.addStretch()
            self.main_widget.stak.addWidget(page)

        self.current_page = 0
        self.update_page()

    def build_movie_card(self, movie):
        card = QFrame()
        card.setObjectName("movieCard")
        card.setStyleSheet(
            "#movieCard { border: 1px solid #3a3a3a; border-radius: 8px; }"
        )
        card.setFixedHeight(100)

        card_l = QHBoxLayout(card)
        card_l.setContentsMargins(6, 4, 10, 4)
        card_l.setSpacing(12)

        poster = QLabel()
        poster.setFixedSize(52, 80)
        poster.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        img_name = movie.get("poster_url") or "default.jpg"
        pix = QtGui.QPixmap(self.resource_path(f"resources/images/{img_name}"))
        if pix.isNull():
            poster.setText("[нет изображения]")
        else:
            poster.setPixmap(pix.scaled(
                52, 80,
                QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                QtCore.Qt.TransformationMode.SmoothTransformation
            ))
        card_l.addWidget(poster)

        info_l = QVBoxLayout()
        info_l.setSpacing(0)

        title = QLabel(f"<b>{movie['title']}</b>")
        title_font = title.font()
        title_font.setPointSize(title_font.pointSize() + 2)
        title.setFont(title_font)
        info_l.addWidget(title)

        info_l.addWidget(QLabel(f"Длительность: {movie['duration_min']} мин"))

        desc = QLabel(movie.get("description") or "")
        desc.setWordWrap(True)
        info_l.addWidget(desc)
        info_l.addStretch()

        card_l.addLayout(info_l, 1)

        actions_l = QVBoxLayout()
        actions_l.addStretch()
        buy_btn = QPushButton("Купить билет")
        buy_btn.setMinimumWidth(150)
        buy_btn.clicked.connect(lambda _, m=movie: self.open_sessions(m))
        actions_l.addWidget(buy_btn)
        actions_l.addStretch()

        card_l.addLayout(actions_l)
        return card

    def update_page(self):
        total = len(self.pages)
        self.current_page = max(0, min(self.current_page, total - 1))
        self.main_widget.stak.setCurrentIndex(self.current_page)
        self.main_widget.page_label.setText(
            f"Страница {self.current_page + 1} из {total}"
        )
        self.main_widget.back_btn.setEnabled(self.current_page > 0)
        self.main_widget.next_btn.setEnabled(self.current_page < total - 1)

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.update_page()
            self.main_widget.scroll_area.verticalScrollBar().setValue(0)

    def next_page(self):
        if self.current_page < len(self.pages) - 1:
            self.current_page += 1
            self.update_page()
            self.main_widget.scroll_area.verticalScrollBar().setValue(0)

    # Корзина
    def open_sessions(self, movie):
        reserved = {item["seat_id"] for item in self.cart}
        dlg = SessionDialog(movie, self.db_conn, reserved, self)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.cart_item:
            self.cart.append(dlg.cart_item)
            self.update_cart_btn()
            QMessageBox.information(
                self, "Корзина",
                f"Билет на «{movie['title']}» добавлен в корзину."
            )

    def update_cart_btn(self):
        self.main_widget.btn_cart.setText(f"Корзина ({len(self.cart)})")

    def open_cart(self):
        if not self.cart:
            QMessageBox.information(self, "Корзина", "Корзина пока пуста.")
            return

        if not self.user_id:
            QMessageBox.information(self, "Вход", "Для оформления заказа войдите в аккаунт.")
            self.entry_win()
            if not self.user_id:
                return

        dlg = CartDialog(self.cart, self.user_id, self.db_conn, self)
        dlg.exec()
        self.update_cart_btn()

    # Авторизация
    def entry_win(self):
        dlg = AuthDialog(self.db_conn, self)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.user_id = dlg.return_user_id()

            self.main_widget.menu_bar.setVisible(True)
            self.main_widget.enter_btn.setVisible(False)

    # Личный кабинет
    def about_user_triggered(self):
        user = self.db_conn.get_user(self.user_id)
        self.main_widget.wid_about_user.fill(user)
        self.main_widget.wid_about_user.set_edit_mode(False)

        self.main_widget.scroll_area.setVisible(False)
        self.main_widget.page_widget.setVisible(False)
        self.main_widget.wid_about_user.setVisible(True)

    def catalog_triggered(self):
        self.main_widget.wid_about_user.setVisible(False)
        self.main_widget.scroll_area.setVisible(True)
        self.main_widget.page_widget.setVisible(True)

    def logout_triggered(self):
        self.user_id = 0
        self.main_widget.wid_about_user.setVisible(False)
        self.main_widget.scroll_area.setVisible(True)
        self.main_widget.page_widget.setVisible(True)
        self.main_widget.menu_bar.setVisible(False)
        self.main_widget.enter_btn.setVisible(True)

    def enable_edit(self):
        self.main_widget.wid_about_user.set_edit_mode(True)

    def save_user(self):
        w = self.main_widget.wid_about_user
        self.db_conn.update_user(
            self.user_id,
            w.email_edit.text().strip(),
            w.phone_edit.text().strip(),
            w.fio_edit.text().strip()
        )
        QMessageBox.information(self, "Готово", "Данные сохранены")
        w.set_edit_mode(False)

    def change_password(self):
        dlg = PassEditDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            old, new = dlg.get_values()
            ok = self.db_conn.update_password(self.user_id, old, new)
            if ok:
                QMessageBox.information(self, "Готово", "Пароль изменён")
            else:
                QMessageBox.warning(self, "Ошибка", "Неверный текущий пароль")
