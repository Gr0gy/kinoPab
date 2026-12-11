import sys

from PyQt6.QtWidgets import QApplication, QMessageBox

from db import get_connection
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    try:
        conn = get_connection()
        conn.close()
    except Exception as e:
        QMessageBox.critical(
            None, "Ошибка БД",
            f"Не удалось подключиться к PostgreSQL:\n{e}\n\n"
            "Проверьте файл .env и что база kinopab создана."
        )
        sys.exit(1)

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()