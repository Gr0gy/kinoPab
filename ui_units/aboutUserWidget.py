from PyQt6.QtWidgets import *


class AboutUserWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        main_l = QVBoxLayout(self)
        main_l.addWidget(QLabel("<h2>Личный кабинет</h2>"))

        form = QFormLayout()

        self.email_edit = QLineEdit()
        self.phone_edit = QLineEdit()
        self.fio_edit = QLineEdit()

        form.addRow("Email:", self.email_edit)
        form.addRow("Телефон:", self.phone_edit)
        form.addRow("ФИО:", self.fio_edit)

        main_l.addLayout(form)

        self.edit_btn = QPushButton("Редактировать информацию")
        self.save_btn = QPushButton("Сохранить")
        self.pass_btn = QPushButton("Изменить пароль")

        btns = QHBoxLayout()
        btns.addWidget(self.edit_btn)
        btns.addWidget(self.save_btn)
        btns.addWidget(self.pass_btn)
        main_l.addLayout(btns)

        main_l.addStretch()
        self.set_edit_mode(False)

    def set_edit_mode(self, enabled: bool):
        self.email_edit.setReadOnly(not enabled)
        self.phone_edit.setReadOnly(not enabled)
        self.fio_edit.setReadOnly(not enabled)
        self.save_btn.setEnabled(enabled)

    def fill(self, user: dict):
        if not user:
            return
        self.email_edit.setText(user.get("email", "") or "")
        self.phone_edit.setText(user.get("phone", "") or "")
        self.fio_edit.setText(user.get("full_name", "") or "")
