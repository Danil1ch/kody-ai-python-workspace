"""Иконка приложения из ``resources/kody_icon.svg``.

Для PyInstaller на Windows: ``pyinstaller --icon=resources/kody_icon.ico ...`` —
файл ``.ico`` добавь конвертацией из этого SVG (Inkscape, онлайн-конвертер и т.п.).
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QRectF, QSize, Qt
from PyQt6.QtGui import QIcon, QPainter, QPixmap


def application_icon_svg_path() -> Path:
    """SVG рядом с корнем репозитория."""
    return Path(__file__).resolve().parents[2] / "resources" / "kody_icon.svg"


def ico_path_for_packaging() -> Path:
    """Путь к ``.ico`` для ``pyinstaller --icon=...``, если файл добавлен вручную."""
    return Path(__file__).resolve().parents[2] / "resources" / "kody_icon.ico"


def _pixmap_from_svg(renderer: object, size: int) -> QPixmap:
    pix = QPixmap(QSize(size, size))
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    renderer.render(painter, QRectF(0, 0, float(size), float(size)))
    painter.end()
    return pix


def load_application_icon() -> QIcon:
    """
    Многоразмерная :class:`QIcon` для окна и панели задач.

    Без PyQt6.QtSvg иконка будет пустой (проверь установку пакета с SVG).
    """
    path = application_icon_svg_path()
    if not path.is_file():
        return QIcon()

    try:
        from PyQt6.QtSvg import QSvgRenderer
    except ImportError:
        return QIcon()

    renderer = QSvgRenderer(str(path))
    if not renderer.isValid():
        return QIcon()

    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(_pixmap_from_svg(renderer, size))
    return icon


def apply_icon_to_application() -> QIcon:
    """Вызов после ``QApplication`` — задаёт иконку для всех окон приложения."""
    from PyQt6.QtWidgets import QApplication

    icon = load_application_icon()
    app = QApplication.instance()
    if app and not icon.isNull():
        app.setWindowIcon(icon)
    return icon
