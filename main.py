import sys

from PyQt6.QtWidgets import QApplication, QMessageBox

from db_units.qwer_plpgsql import QwerysSql
from mainWindow import MainWindow


def main():
    app = QApplication(sys.argv)

    try:
        db = QwerysSql()
        db.conn.close()
    except Exception as ex:
        QMessageBox.critical(
            None,
            "Ошибка подключения",
            "Не удалось подключиться к PostgreSQL:\n"
            f"{ex}\n\n"
            "Проверьте параметры подключения в файле .env "
            "и наличие базы данных kinopab."
        )
        sys.exit(1)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
