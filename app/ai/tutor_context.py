"""Сборка контекста для AI-наставника из профиля и конфига (workspace).

Использование:
- :meth:`KodyWebMainBridge.getTutorContext` (web-shell) — JSON для фронта / отладки.
- :func:`build_tutor_context_text` — вставка в системный промпт или вызовы API из Python
  (например, когда к WebMainWindow добавят чат; см. также :func:`app.ai.prompts.build_system_prompt`).
"""

from __future__ import annotations

import json
from app.storage.database import Database


def build_tutor_context_text(
    *,
    user_name: str,
    goal: str,
    level: str,
    learning_style: str,
    language: str,
) -> str:
    """Короткий нарратив для системного промпта или метаданных запроса к модели."""
    parts = [
        f"Пользователь: {user_name or 'ученик'}.",
        f"Цель обучения: {goal or '—'}.",
        f"Уровень: {level or '—'}.",
        f"Стиль обучения: {learning_style or '—'}.",
        f"Язык интерфейса: {language or 'ru'}.",
    ]
    parts.append(
        "Отвечай простым языком, веди по шагам, не давай готовое решение сразу, "
        "если ученик явно не просит именно готовый код."
    )
    return " ".join(parts)


def build_tutor_context_bundle(db: Database, bundle_root=None) -> dict[str, object]:
    prof = db.get_profile_always()
    cfg = db.get_config()
    lang = (cfg.language or prof.language or "ru").strip() or "ru"
    name = (prof.name or "").strip() or "Студент"
    goal = (prof.goal or "").strip()
    level = (prof.level or "").strip()
    style = (prof.style or "").strip()
    text = build_tutor_context_text(
        user_name=name,
        goal=goal,
        level=level,
        learning_style=style,
        language=lang,
    )
    return {
        "ok": True,
        "userName": name,
        "goal": goal,
        "level": level,
        "learningStyle": style,
        "language": lang,
        "currentLessonId": "",
        "currentLessonTitle": "",
        "currentPhase": "",
        "currentLessonGoal": "",
        "contextText": text,
    }
