"""Пользовательский каталог данных Kody (Windows: %LOCALAPPDATA%\\Kody\\data)."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def kody_user_data_dir() -> Path:
    """
    Каталог для БД, JSON состояния и профиля WebEngine (не код приложения).

    Переопределение: переменная окружения ``KODY_DATA_DIR``.
    """
    override = (os.environ.get("KODY_DATA_DIR") or "").strip()
    if override:
        p = Path(override).expanduser()
        p.mkdir(parents=True, exist_ok=True)
        return p

    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home())
        p = Path(base) / "Kody" / "data"
    elif sys.platform == "darwin":
        p = Path.home() / "Library" / "Application Support" / "Kody" / "data"
    else:
        p = Path.home() / ".local" / "share" / "Kody" / "data"
    p.mkdir(parents=True, exist_ok=True)
    return p


def migrate_legacy_app_data_from_project_root(legacy_root: Path) -> None:
    """
    Однократный перенос ``kody.db`` и ``tmp/*.json`` из корня проекта в user data.

    Срабатывает только если в новом месте ещё нет ``kody.db`` — не затирает AppData.
    """
    dest = kody_user_data_dir()
    dest_db = dest / "kody.db"
    legacy_db = Path(legacy_root) / "kody.db"
    if legacy_db.is_file() and not dest_db.is_file():
        try:
            shutil.move(str(legacy_db), str(dest_db))
        except OSError:
            try:
                shutil.copy2(str(legacy_db), str(dest_db))
            except OSError:
                pass
    legacy_tmp = Path(legacy_root) / "tmp"
    if not legacy_tmp.is_dir():
        return
    for name in (
        "workspace_state.json",
        "learning_map.json",
        "chat_history.json",
    ):
        src = legacy_tmp / name
        if not src.is_file():
            continue
        dst = dest / name
        if dst.is_file():
            continue
        try:
            shutil.move(str(src), str(dst))
        except OSError:
            try:
                shutil.copy2(str(src), str(dst))
            except OSError:
                pass
