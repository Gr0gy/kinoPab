from PyQt6.QtWidgets import *


class PassEditDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Изменить пароль")
        self.resize(350, 200)

        form = QFormLayout()

        self.old_pass = QLineEdit()
        self.old_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pass = QLineEdit()
        self.new_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.rep_pass = QLineEdit()
        self.rep_pass.setEchoMode(QLineEdit.EchoMode.Password)

        form.addRow("Текущий пароль:", self.old_pass)
        form.addRow("Новый пароль:", self.new_pass)
        form.addRow("Повтор пароля:", self.rep_pass)

        btns = QHBoxLayout()
        ok_btn = QPushButton("Сохранить")
        cancel_btn = QPushButton("Отмена")
        ok_btn.clicked.connect(self.on_ok)
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)

        wrap = QVBoxLayout()
        wrap.addLayout(form)
        wrap.addLayout(btns)
        self.setLayout(wrap)

    def on_ok(self):
        if not self.old_pass.text() or not self.new_pass.text():
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return
        if self.new_pass.text() != self.rep_pass.text():
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают")
            return
        self.accept()

    def get_values(self):
        return self.old_pass.text(), self.new_pass.text()
