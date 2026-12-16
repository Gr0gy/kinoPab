from PyQt6.QtWidgets import *

from ui_units.aboutUserWidget import AboutUserWidget


class MainWidget(QWidget):
    def __init__(self):
        super().__init__()
        main_l = QVBoxLayout(self)

        # Меню (изначально скрыто)
        self.menu_bar = QMenuBar(self)
        self.user_menu = self.menu_bar.addMenu("Личный кабинет")
        self.act_about = self.user_menu.addAction("О пользователе")
        self.act_catalog = self.user_menu.addAction("Каталог")
        self.act_logout = self.user_menu.addAction("Выйти")
        self.menu_bar.setVisible(False)

        main_l.addWidget(self.menu_bar)

        # Верхняя панель с кнопкой "Войти"
        top = QHBoxLayout()
        top.addStretch()
        self.btn_cart = QPushButton("Корзина (0)")
        top.addWidget(self.btn_cart)
        self.enter_btn = QPushButton("Войти")
        top.addWidget(self.enter_btn)
        main_l.addLayout(top)

        # Центральная часть: прокрутка с карточками
        self.mid = QHBoxLayout()
        self.scroll_area = QScrollArea()
        self.scroll_w = QWidget()
        self.scroll_w_l = QHBoxLayout(self.scroll_w)
        self.stak = QStackedLayout()
        self.scroll_w_l.addLayout(self.stak)
        self.scroll_area.setWidget(self.scroll_w)
        self.scroll_area.setWidgetResizable(True)

        self.wid_about_user = AboutUserWidget()
        self.wid_about_user.setVisible(False)

        self.mid.addWidget(self.scroll_area)
        self.mid.addWidget(self.wid_about_user)
        main_l.addLayout(self.mid)

        # Постраничная навигация
        self.page_widget = QWidget()
        page_l = QHBoxLayout(self.page_widget)
        page_l.setContentsMargins(0, 0, 0, 0)
        page_l.addStretch()
        self.back_btn = QPushButton("← Назад")
        self.page_label = QLabel("1 / 1")
        self.next_btn = QPushButton("Вперёд →")
        page_l.addWidget(self.back_btn)
        page_l.addWidget(self.page_label)
        page_l.addWidget(self.next_btn)
        page_l.addStretch()
        main_l.addWidget(self.page_widget)
