"""Настройка логгеров Kody: по умолчанию без вывода; утилиты redact/truncate при необходимости."""

from __future__ import annotations

import logging
import os
import re
import sys
from pathlib import Path

_SENSITIVE = re.compile(
    r"(api[_-]?key|authorization|bearer\s+|\"key\"\s*:\s*|x-api-key|password)\s*[:=]\s*[^\s\"']+",
    re.I,
)


def truncate(text: str, max_len: int = 4000) -> str:
    t = text if isinstance(text, str) else repr(text)
    if len(t) <= max_len:
        return t
    return t[: max_len - 3] + "..."


def redact_secrets(text: str) -> str:
    """Грубое затирание похожих на секреты фрагментов в произвольном тексте."""
    if not text:
        return ""
    t = str(text)
    t = _SENSITIVE.sub(r"\1=<redacted>", t)
    # длинные непрерывные base64-подобные токены в query (редко)
    t = re.sub(r"sk-[a-zA-Z0-9]{20,}", "sk-<redacted>", t)
    return t


def default_log_dir() -> Path:
    override = (os.environ.get("KODY_LOG_DIR") or "").strip()
    if override:
        return Path(override).expanduser()
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home())
        return Path(base) / "Kody" / "logs"
    return Path.home() / ".local" / "share" / "Kody" / "logs"


def setup_application_logging() -> Path:
    """
    Отключает вывод логов приложения ``kody.*`` (без файла и stderr).
    Возвращает путь к ``kody.log`` для совместимости; запись не ведётся.
    """
    log_dir = default_log_dir()
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "kody.log"

    root_kody = logging.getLogger("kody")
    root_kody.handlers.clear()
    root_kody.addHandler(logging.NullHandler())
    root_kody.setLevel(logging.CRITICAL + 1)
    root_kody.propagate = False

    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("urllib3.connectionpool").setLevel(logging.WARNING)

    return log_file
