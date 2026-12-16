from PyQt6.QtWidgets import *


class AuthDialog(QDialog):
    def __init__(self, db_conn, parent=None):
        super().__init__(parent)
        self.db_conn = db_conn
        self.user_id = None

        self.setWindowTitle("Авторизация — kinoPab")
        self.resize(400, 300)

        main_l = QVBoxLayout(self)
        self.stack = QStackedLayout()
        main_l.addLayout(self.stack)

        # Авторизация
        self.page1 = QWidget()
        p1_l = QVBoxLayout(self.page1)
        p1_l.addWidget(QLabel("<h3>Авторизация</h3>"))

        p1_l.addWidget(QLabel("Email:"))
        self.login_email = QLineEdit()
        p1_l.addWidget(self.login_email)

        p1_l.addWidget(QLabel("Пароль:"))
        self.login_pass = QLineEdit()
        self.login_pass.setEchoMode(QLineEdit.EchoMode.Password)
        p1_l.addWidget(self.login_pass)

        self.login_btn = QPushButton("Войти")
        self.login_btn.clicked.connect(self.try_login)
        p1_l.addWidget(self.login_btn)

        self.to_reg_btn = QPushButton("Регистрация")
        self.to_reg_btn.clicked.connect(self.show_page2)
        p1_l.addWidget(self.to_reg_btn)
        p1_l.addStretch()

        # Регистрация
        self.page2 = QWidget()
        p2_l = QVBoxLayout(self.page2)
        p2_l.addWidget(QLabel("<h3>Регистрация</h3>"))
        p2_l.addWidget(QLabel("Раздел находится в разработке."))
        p2_l.addStretch()

        self.to_login_btn = QPushButton("Назад к авторизации")
        self.to_login_btn.clicked.connect(self.show_page1)
        p2_l.addWidget(self.to_login_btn)

        self.stack.addWidget(self.page1)
        self.stack.addWidget(self.page2)

    def show_page1(self):
        self.stack.setCurrentIndex(0)

    def show_page2(self):
        self.stack.setCurrentIndex(1)

    def try_login(self):
        email = self.login_email.text().strip()
        password = self.login_pass.text().strip()

        if not email or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        user_id = self.db_conn.check_user(email, password)
        if user_id:
            self.user_id = user_id
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный email или пароль")

    def return_user_id(self):
        return self.user_id
