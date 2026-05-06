from __future__ import annotations

from pathlib import Path

from PyQt6.QtWidgets import QApplication


def apply_theme(app: QApplication, theme: str) -> None:
    """Load ``dark.qss`` or ``light.qss`` из ``assets/styles/`` и установить stylesheet."""
    root = Path(__file__).resolve().parents[2]
    name = "light.qss" if theme.strip().lower() == "light" else "dark.qss"
    path = root / "assets" / "styles" / name
    if path.is_file():
        sheet = path.read_text(encoding="utf-8")
        app.setStyleSheet(sheet)
    else:
        app.setStyleSheet("")
