from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QLabel, QMessageBox, QHBoxLayout
)
from db import fetch_one


class AuthDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.user = None
        self.setWindowTitle("Вход")
        self.setMinimumWidth(320)

        root = QVBoxLayout(self)
        title = QLabel("Вход в Кинопаб")
        f = title.font()
        f.setBold(True)
        title.setFont(f)
        root.addWidget(title)

        form = QFormLayout()
        self.ed_login = QLineEdit("student")
        self.ed_password = QLineEdit("student123")
        self.ed_password.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Логин:", self.ed_login)
        form.addRow("Пароль:", self.ed_password)
        root.addLayout(form)

        btns = QHBoxLayout()
        btns.addStretch()
        btn_cancel = QPushButton("Отмена")
        btn_cancel.clicked.connect(self.reject)
        btn_login = QPushButton("Войти")
        btn_login.clicked.connect(self._login)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_login)
        root.addLayout(btns)

    def _login(self):
        login = self.ed_login.text().strip()
        password = self.ed_password.text()
        user = fetch_one(
            "SELECT id, login, full_name FROM users "
            "WHERE login=%s AND password=%s",
            (login, password)
        )
        if not user:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            return
        self.user = dict(user)
        self.accept()