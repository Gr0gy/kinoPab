from PyQt6.QtWidgets import *


class AuthDialog(QDialog):
    def __init__(self, db_conn, parent=None):
        super().__init__(parent)
        self.db_conn = db_conn
        self.user_id = None

        self.setWindowTitle("Авторизация — kinoPab")
        self.resize(420, 420)

        main_l = QVBoxLayout(self)
        self.stack = QStackedLayout()
        main_l.addLayout(self.stack)

        # Авторизация
        self.page1 = QWidget()
        p1_l = QVBoxLayout(self.page1)
        p1_l.addWidget(QLabel("<h3>Авторизация</h3>"))

        p1_l.addWidget(QLabel("Email:"))
        self.login_email = QLineEdit()
        self.login_email.setPlaceholderText("example@mail.ru")
        p1_l.addWidget(self.login_email)

        p1_l.addWidget(QLabel("Пароль:"))
        self.login_pass = QLineEdit()
        self.login_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_pass.returnPressed.connect(self.try_login)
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

        form = QFormLayout()

        self.reg_fio = QLineEdit()
        self.reg_fio.setPlaceholderText("Иванов Иван Иванович")
        form.addRow("ФИО:", self.reg_fio)

        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("example@mail.ru")
        form.addRow("Email:", self.reg_email)

        self.reg_phone = QLineEdit()
        self.reg_phone.setPlaceholderText("+7 900 000-00-00")
        form.addRow("Телефон:", self.reg_phone)

        self.reg_pass = QLineEdit()
        self.reg_pass.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Пароль:", self.reg_pass)

        self.reg_pass2 = QLineEdit()
        self.reg_pass2.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_pass2.returnPressed.connect(self.try_register)
        form.addRow("Повтор пароля:", self.reg_pass2)

        p2_l.addLayout(form)

        self.reg_btn = QPushButton("Зарегистрироваться")
        self.reg_btn.clicked.connect(self.try_register)
        p2_l.addWidget(self.reg_btn)

        self.to_login_btn = QPushButton("Назад к авторизации")
        self.to_login_btn.clicked.connect(self.show_page1)
        p2_l.addWidget(self.to_login_btn)
        p2_l.addStretch()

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

    def try_register(self):
        fio = self.reg_fio.text().strip()
        email = self.reg_email.text().strip()
        phone = self.reg_phone.text().strip()
        password = self.reg_pass.text().strip()
        password2 = self.reg_pass2.text().strip()

        if not fio or not email or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните ФИО, email и пароль")
            return
        if "@" not in email or "." not in email.split("@")[-1]:
            QMessageBox.warning(self, "Ошибка", "Введите корректный email")
            return
        if len(password) < 4:
            QMessageBox.warning(self, "Ошибка", "Пароль должен быть не короче 4 символов")
            return
        if password != password2:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают")
            return

        user_id = self.db_conn.register_user(email, phone, fio, password)
        if not user_id:
            QMessageBox.warning(
                self, "Ошибка",
                "Пользователь с таким email уже существует"
            )
            return

        self.user_id = user_id
        QMessageBox.information(self, "Готово", "Регистрация прошла успешно. Вы вошли в аккаунт.")
        self.accept()

    def return_user_id(self):
        return self.user_id
