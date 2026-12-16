from PyQt6 import QtCore, QtGui
from PyQt6.QtWidgets import *

from db_units.qwer_plpgsql import QwerysSql
from ui_units.mainWidget import MainWidget
from ui_units.authDialog import AuthDialog
from ui_units.passEditDialog import PassEditDialog
from ui_units.sessionDialog import SessionDialog
from ui_units.cartDialog import CartDialog


class MainWindow(QMainWindow):
    def __init__(self, user_id=0):
        super().__init__()
        self.setWindowTitle("kinoPab — билеты в кинотеатры Москвы")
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

        self.main_widget.wid_about_user.edit_btn.clicked.connect(self.enable_edit)
        self.main_widget.wid_about_user.save_btn.clicked.connect(self.save_user)
        self.main_widget.wid_about_user.pass_btn.clicked.connect(self.change_password)

    # Каталог
    def show_films(self):
        page_card_w = QWidget()
        page_card_l = QGridLayout(page_card_w)
        page_card_l.setSpacing(16)

        for i, movie in enumerate(self.data):
            card = QWidget()
            card.setFixedSize(250, 460)
            c_l = QVBoxLayout(card)

            lb_img = QLabel()
            img_name = movie.get("poster_url") or "default.jpg"
            pix = QtGui.QPixmap(f"resources/images/{img_name}")
            if pix.isNull():
                lb_img.setText("[нет изображения]")
            else:
                lb_img.setPixmap(pix.scaled(
                    220, 280,
                    QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                    QtCore.Qt.TransformationMode.SmoothTransformation
                ))
            c_l.addWidget(lb_img)

            c_l.addWidget(QLabel(f"<b>{movie['title']}</b>"))
            c_l.addWidget(QLabel(f"Длительность: {movie['duration_min']} мин"))
            c_l.addWidget(QLabel(f"Описание: {(movie['description'] or '')[:80]}..."))
            c_l.addStretch()

            buy_btn = QPushButton("Купить билет")
            buy_btn.clicked.connect(lambda _, m=movie: self.open_sessions(m))
            c_l.addWidget(buy_btn)

            page_card_l.addWidget(card, i // 3, i % 3)

        self.main_widget.stak.addWidget(page_card_w)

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
        self.main_widget.wid_about_user.setVisible(True)

    def catalog_triggered(self):
        self.main_widget.wid_about_user.setVisible(False)
        self.main_widget.scroll_area.setVisible(True)

    def logout_triggered(self):
        self.user_id = 0
        self.main_widget.wid_about_user.setVisible(False)
        self.main_widget.scroll_area.setVisible(True)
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
