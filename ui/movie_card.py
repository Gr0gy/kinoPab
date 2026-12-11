import os

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QFrame, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QSizePolicy
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
DEFAULT_IMAGE = os.path.join(IMAGES_DIR, "default.png")


def load_poster(poster_path, width=260, height=360) -> QPixmap:
    """Загружает постер. Если файла нет или поле пустое — берёт default.png."""
    candidates = []
    if poster_path:
        candidates.append(os.path.join(IMAGES_DIR, poster_path))
    candidates.append(DEFAULT_IMAGE)

    for path in candidates:
        if os.path.exists(path):
            pix = QPixmap(path)
            if not pix.isNull():
                return pix.scaled(
                    width, height,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
    return QPixmap()


class MovieCard(QFrame):
    buy_clicked = pyqtSignal(dict)

    def __init__(self, movie: dict, min_price: float, parent=None):
        super().__init__(parent)
        self.movie = movie
        self.setFrameShape(QFrame.Shape.Box)
        self.setFixedWidth(280)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        # Постер
        poster = QLabel()
        poster.setAlignment(Qt.AlignmentFlag.AlignCenter)
        poster.setFixedHeight(360)
        pix = load_poster(movie.get("poster_path"))
        if not pix.isNull():
            poster.setPixmap(pix)
        else:
            poster.setText("Изображение недоступно")
        layout.addWidget(poster)

        # Название
        title = QLabel(movie["title"])
        f = title.font()
        f.setBold(True)
        title.setFont(f)
        title.setWordWrap(True)
        layout.addWidget(title)

        # Информация
        info = QLabel(
            f"{movie['genre']}\n"
            f"Длительность: {movie['duration_min']} мин. "
            f"Возраст: {movie['age_limit']}"
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        # Описание
        desc = QLabel(movie.get("description") or "")
        desc.setWordWrap(True)
        desc.setMaximumHeight(60)
        layout.addWidget(desc)

        # Цена и кнопка
        bottom = QHBoxLayout()
        price_lbl = QLabel(f"от {min_price:.0f} руб.")
        pf = price_lbl.font()
        pf.setBold(True)
        price_lbl.setFont(pf)
        bottom.addWidget(price_lbl)
        bottom.addStretch()

        btn = QPushButton("Выбрать сеанс")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(lambda: self.buy_clicked.emit(self.movie))
        bottom.addWidget(btn)

        layout.addLayout(bottom)
        layout.addStretch()