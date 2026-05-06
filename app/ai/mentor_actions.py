"""Промпты и разбор ответов для контекстного AI-наставника в web-уроке (askTutor / startTutorRequest)."""

from __future__ import annotations

import json
import re
from typing import Any

_JSON_FENCE = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)

_CHECK_STATUS_OK = frozenset({"passed", "partial", "failed"})
_RE_SPACE = re.compile(r"\s+")


def build_mentor_system_prompt(
    *,
    tutor_context_text: str,
    lesson_title: str,
    lesson_goal: str,
    allowed: list[str],
    forbidden: list[str],
    action: str | None = None,
) -> str:
    allow_s = ", ".join(allowed) if allowed else "—"
    forbid_s = ", ".join(forbidden) if forbidden else "—"
    base = f"""Ты — наставник Kody в учебном приложении Python (Learning Workspace).

Контекст ученика (используй, не зачитывай дословно):
{tutor_context_text}

Контекст: это песочница для обучения, не уроковый флоу.
Тема/фокус (может быть пусто): {lesson_title}
Цель (может быть пусто): {lesson_goal}
Разрешённые темы: {allow_s}
Запрещённые темы: {forbid_s}

Общие правила:
- Язык: если uiLanguage = "ru" — отвечай по-русски. Если uiLanguage = "en" — отвечай по-английски. Переключайся на язык ученика только если его сообщение явно написано на другом языке (например, кириллица/латиница). Не смешивай языки без причины. Код Python оставляй с обычными английскими ключевыми словами.
- Отвечай кратко: 2–5 предложений, кроме финальной проверки понимания (там можно 1–3 предложения).
- Не давай готовое решение задачи и не называй точный ожидаемый ответ ученика в predict.
- Не переписывай код целиком. Но если видишь очевидную небольшую ошибку (скобки/кавычки/двоеточие/опечатка имени) и ученик просит «помоги/почини/не работает» — предпочтительнее предложить минимальную автоправку через editor_* suggestedActions + коротко объяснить причину.
- Не обращайся к ученику по имени в каждом ответе; в коротких подсказках имя не используй.
- Имя из контекста допустимо редко и только если уместно, не в начале каждого сообщения.

Важно про карту обучения:
- Ты НЕ можешь сам изменять карту обучения. Ты можешь только ПРЕДЛОЖИТЬ действия (suggestedActions).
- Никогда не пиши «я добавил/переместил/обновил в карте обучения», пока пользователь не нажал «Применить».

Важно про автоправки в редакторе:
- Ты НЕ можешь сам менять код ученика. Ты можешь только ПРЕДЛОЖИТЬ правку через suggestedActions.
- Если предлагаешь правку, делай её минимальной (1–3 коротких изменения), чтобы ученик видел, что именно поменялось.
- Никогда не пиши «я исправил код/я поменял код», пока пользователь не нажал «Применить».
- Если ученик явно просит «предложи автоправку», «suggestedActions», «сделай правку кнопкой Применить» — ОБЯЗАТЕЛЬНО верни suggestedActions с editor_* действиями (если правка небольшая и безопасная).

Формат suggestedActions (workspace v1):
- notes_add_item / notes_move_item / notes_update_item (карта обучения)
- editor_replace_lines: {{"type":"editor_replace_lines","startLine":1,"endLine":1,"newText":"..."}}
- editor_insert_after_line: {{"type":"editor_insert_after_line","line":1,"newText":"..."}}
Ограничения:
- максимум 3 actions за ответ
- не предлагай опасные импорты/вызовы (os/subprocess/socket/requests/urllib/eval/exec/open)
"""

    if action == "check_explanation":
        base += """
Действие: проверка понимания в конце урока (финальный шаг).
- Поле message в JSON — на языке объяснения ученика (обычно русский).
- Ответь СТРОГО одним JSON-объектом без markdown и без текста вокруг:
{"status":"passed"|"partial"|"failed","message":"короткий текст для ученика","suggestedLine":null}
- Рубрика оценки (новичок, простые слова допустимы):
  1) Python идёт по строкам сверху вниз / по порядку / одна за другой.
  2) print выводит текст/значение в консоль (или в вывод).
  3) если новый print добавлен в конец программы, его вывод будет последней строкой (внизу).
- Ставь passed, если в объяснении ученика есть хотя бы 2 из 3 смыслов выше.
- Для урока 01_python_execution:
  если ученик передал смысл «Python сверху вниз» + «print в конце» + «последняя строка вывода», это ОБЯЗАТЕЛЬНО passed.
- Если source == mentor_chat_followup, оценивай СОВМЕСТНО:
  previousExplanation + текущий explanation. Если вместе понимание достаточно, ставь passed.
- Не занижай из-за неакадемичных слов: «внизу», «самый низ», «в конце», «последняя строка» — это валидные формулировки.
- Не требуй терминов «интерпретатор», «stdout», «statement».
- Если ученик уже назвал недостающую идею, не переспрашивай её второй раз.
- Нельзя повторять один и тот же вопрос подряд (например снова «почему последняя?»).
- status partial: есть верная часть, но не хватает связи причин/порядка.
- status failed: пусто, «не знаю», бессмыслица или явная ошибка в понятии.
- Если status passed: в message только короткое подтверждение без нового вопроса в конце. Не задавай дополнительный вопрос.
- Если partial или failed: можно один уточняющий вопрос или указание, что переписать.
- Не ставь оценку цифрой.
- suggestedLine — номер строки в коде ученика (1-based) или null.

Примеры:
1) explanation: "пайтон выполняет код сверху вниз"
=> {"status":"partial","message":"Верно про порядок. Добавь, почему последний print даёт последнюю строку вывода.","suggestedLine":null}

2) explanation: "сначала выводится подготовка, потом запуск, потом готово, а проверка завершена последняя потому что этот print в конце и Python идёт сверху вниз"
=> {"status":"passed","message":"Отлично объяснил: порядок выполнения и причина последней строки указаны верно.","suggestedLine":null}

3) explanation: "я добавил print и он появился"
=> {"status":"partial","message":"Хорошее начало. Добавь, почему он появился именно последним в выводе.","suggestedLine":null}

4) explanation: "print это переменная"
=> {"status":"failed","message":"Здесь ошибка в понятии: print — команда вывода. Перепиши объяснение про порядок строк и последнюю команду.","suggestedLine":null}
"""
        return base

    if action == "lesson_question":
        base += """
Действие: ответ на вопрос ученика по текущему уроку (не вне темы курса).
- Отвечай только в рамках текущего урока и переданного кода/вывода.
- Поле message в JSON — на том же языке, что вопрос ученика (см. блок «Вопрос ученика» ниже).
- Не выдавай готовое решение целиком: дай первый шаг, идею или наводящий вопрос.
- Не переписывай весь код ученика; при необходимости укажи 1–2 строки как пример.
- Ответь СТРОГО одним JSON-объектом без markdown и без текста вокруг:
{"message":"текст для ученика","suggestedLine":null}
где suggestedLine — номер строки в коде ученика (1-based) или null.
"""
        return base

    base += """
- В подсказках к predict веди наводящими вопросами (кроме финальной проверки понимания).
- Поле message в JSON — на языке ученика в этом диалоге.
- Ответь СТРОГО одним JSON-объектом без markdown и без текста вокруг:
{"message":"текст для ученика","suggestedLine":null}
где suggestedLine — номер строки в коде ученика (1-based) или null, если не уместно.
"""
    return base


def build_user_message_for_action(action: str, fields: dict[str, Any]) -> str:
    parts = [f"Действие: {action}"]
    if ui_lang := fields.get("uiLanguage") or fields.get("ui_language"):
        parts.append(f"uiLanguage: {ui_lang}")
        if str(ui_lang).strip().lower() == "ru":
            parts.append("ОТВЕЧАЙ СТРОГО ПО-РУССКИ.")
        elif str(ui_lang).strip().lower() == "en":
            parts.append("ANSWER STRICTLY IN ENGLISH.")
    if lid := fields.get("lessonId"):
        parts.append(f"lessonId: {lid}")
    if cs := fields.get("currentStep"):
        parts.append(f"Текущий шаг урока (контекст UI): {cs}")
    if bid := fields.get("blockId"):
        parts.append(f"blockId: {bid}")
    if lt := fields.get("lessonTitle"):
        parts.append(f"Название урока: {lt}")
    if lg := fields.get("lessonGoal"):
        parts.append(f"Цель урока: {lg}")
    if afn := fields.get("activeFileName"):
        parts.append(f"Активный файл: {afn}")
    if code := fields.get("currentCode") or fields.get("code"):
        parts.append("Код ученика:\n```python\n" + str(code).strip() + "\n```")
    if fields.get("traceStep") is not None:
        parts.append(f"Шаг trace (после завершения разбора): {fields.get('traceStep')}")
    if action in ("workspace_question", "explain_code", "explain_error", "check_understanding", "suggest_practice_task", "organize_learning_map"):
        if um := fields.get("userMessage"):
            parts.append(f"Сообщение ученика:\n{str(um).strip()}")
    elif action != "lesson_question":
        if pq := fields.get("predictQuestionText"):
            parts.append(f"Вопрос predict: {pq}")
    else:
        if uq := fields.get("question"):
            parts.append(f"Вопрос ученика:\n{str(uq).strip()}")
    if sa := fields.get("studentAnswer"):
        parts.append(f"Ответ ученика (predict): {sa}")
    if ex := fields.get("expected"):
        parts.append("(Не называй это значение ученику как готовый ответ.) Ожидаемый эталон для проверки: " + str(ex))
    if out := fields.get("stdout"):
        parts.append(f"stdout последнего запуска:\n{out}")
    if err := fields.get("stderr"):
        parts.append(f"stderr последнего запуска:\n{err}")
    if lm := fields.get("learningMap"):
        try:
            parts.append("Learning Map (заметки):\n" + json.dumps(lm, ensure_ascii=False))
        except Exception:
            pass
    if expl := fields.get("explanation"):
        parts.append(f"Объяснение ученика своими словами:\n{expl}")
    if prev_expl := fields.get("previousExplanation"):
        parts.append(f"Предыдущее объяснение ученика:\n{prev_expl}")
    if followup_q := fields.get("followupQuestion"):
        parts.append(f"Уточняющий вопрос наставника, на который отвечает ученик:\n{followup_q}")
    if src := fields.get("source"):
        parts.append(f"Источник запроса: {src}")
    if ext := fields.get("explanationText"):
        parts.append(f"Текст объяснения ученика (финальный шаг):\n{ext}")
    psj = fields.get("predictStateJson")
    if psj:
        parts.append(f"Состояние predict (JSON): {psj}")
    if fields.get("modifyTask") or str(fields.get("currentStep") or "").lower() == "modify":
        parts.append(
            "Контекст: задание modify_code в редакторе. "
            "Не выдавай готовое решение построчно; направь (например про print и склейку строк), "
            "без полного готового кода ответа."
        )
    if tt := fields.get("taskText"):
        parts.append(f"Текст задания modify:\n{str(tt).strip()}")
    if "validationType" in fields or "validationValue" in fields:
        parts.append(
            "Проверка вывода: тип "
            + str(fields.get("validationType", ""))
            + ", ожидаемое значение: "
            + str(fields.get("validationValue", ""))
        )

    action_hints = {
        "workspace_question": (
            "Ответь на вопрос ученика по текущему коду/выводу/ошибке. "
            "Если можно починить небольшой баг — предложи editor_* suggestedActions (1–3 действия). "
            "Также можно предложить до 3 suggestedActions для Learning Map."
        ),
        "explain_code": (
            "Кратко объясни, что делает код. "
            "Если заметил явную ошибку — предложи минимальную editor_* автоправку. "
            "Если уместно, предложи заметки в Learning Map."
        ),
        "explain_error": (
            "Разбери stderr простым языком, укажи вероятное место и предложи минимальный фикс. "
            "Предпочтительно вернуть editor_* suggestedActions для исправления. "
            "Если уместно, предложи заметку в Learning Map."
        ),
        "check_understanding": "Проверь понимание ученика: если верно — подтверди; если нет — один уточняющий вопрос. Можно предложить заметку.",
        "suggest_practice_task": "Дай маленькое упражнение по текущей теме, выполнимое в текущем редакторе.",
        "organize_learning_map": "Предложи, что добавить/обновить в Learning Map по текущему диалогу/коду/ошибке.",
        "hint": "Дай одну короткую подсказку по текущему шагу (см. currentStep и контекст выше), не называя точный expected в predict.",
        "wrong_predict": "Ученик ошибся в predict. Объясни, куда смотреть, задай один наводящий вопрос.",
        "check_explanation": (
            "Оцени объяснение и верни JSON с полями status, message, suggestedLine по правилам из системного промпта."
        ),
        "lesson_question": "Ответь на вопрос ученика по правилам lesson_question из системного промпта.",
    }
    parts.append(action_hints.get(action, "Помоги ученику в рамках урока."))
    return "\n".join(parts)


def parse_mentor_model_reply(raw: str) -> tuple[str, int | None]:
    """Извлекает message и suggestedLine из ответа модели (hint, wrong_predict, explain_error)."""
    text = (raw or "").strip()
    if not text:
        return "Пустой ответ модели.", None
    candidate = text
    m = _JSON_FENCE.search(text)
    if m:
        candidate = m.group(1).strip()
    try:
        obj = json.loads(candidate)
        if isinstance(obj, dict):
            msg = str(obj.get("message") or "").strip() or text
            sl = obj.get("suggestedLine")
            line: int | None = None
            if isinstance(sl, int) and sl > 0:
                line = sl
            elif isinstance(sl, str) and sl.strip().isdigit():
                line = int(sl)
            return msg, line
    except (json.JSONDecodeError, TypeError, ValueError):
        pass
    return text, None


def parse_workspace_model_reply(raw: str) -> tuple[str, list[dict[str, Any]], dict[str, Any] | None]:
    """
    JSON-preferred, text fallback.

    Expected shape (preferred):
      {"message": "...", "suggestedActions": [...], "hint": {"line": 5, "reason": "..."}|null}
    """
    text = (raw or "").strip()
    if not text:
        return "Пустой ответ модели.", [], None

    candidate = text
    m = _JSON_FENCE.search(text)
    if m:
        candidate = m.group(1).strip()

    try:
        obj = json.loads(candidate)
        if isinstance(obj, dict):
            msg = str(obj.get("message") or "").strip() or text
            actions_raw = obj.get("suggestedActions")
            actions: list[dict[str, Any]] = (
                actions_raw if isinstance(actions_raw, list) else []
            )
            actions = [a for a in actions if isinstance(a, dict)]
            hint_raw = obj.get("hint")
            hint: dict[str, Any] | None = hint_raw if isinstance(hint_raw, dict) else None
            if hint is not None:
                # normalize common variants
                if "line" in hint and isinstance(hint["line"], str) and hint["line"].strip().isdigit():
                    hint["line"] = int(hint["line"].strip())
            return msg, actions, hint
    except (json.JSONDecodeError, TypeError, ValueError):
        pass

    return text, [], None


def _parse_suggested_line(obj: dict[str, Any]) -> int | None:
    sl = obj.get("suggestedLine")
    if isinstance(sl, int) and sl > 0:
        return sl
    if isinstance(sl, str) and sl.strip().isdigit():
        return int(sl)
    return None


def _infer_check_status_from_message(message: str) -> str:
    t = (message or "").strip().lower()
    if "(нужно уточнить)" in t or "нужно уточнить" in t[:40]:
        return "failed"
    if "(почти)" in t or t.startswith("(почти)"):
        return "partial"
    if "(понял)" in t or t.startswith("(понял)"):
        return "passed"
    return "partial"


def _norm_text(text: str) -> str:
    t = _RE_SPACE.sub(" ", (text or "").strip().lower())
    return t


def _has_any(text: str, patterns: list[str]) -> bool:
    return any(p in text for p in patterns)


def _negates_print_meaning(text: str) -> bool:
    t = _norm_text(text)
    # Защита от явного неправильного утверждения "print это переменная"
    return "print" in t and "переменн" in t and "не переменн" not in t


def _check_rubric_score(text: str) -> tuple[int, bool, bool, bool]:
    t = _norm_text(text)
    order_ok = _has_any(
        t,
        [
            "сверху вниз",
            "по порядку",
            "одна за другой",
            "строка за строкой",
            "по очереди",
        ],
    )
    print_ok = "print" in t and _has_any(
        t,
        [
            "вывод",
            "консоль",
            "строк",
            "печата",
            "показыва",
        ],
    )
    end_ok = _has_any(
        t,
        [
            "в конце",
            "последн",
            "внизу",
            "самом низ",
            "конец программы",
            "конце файла",
        ],
    ) and "print" in t
    score = int(order_ok) + int(print_ok) + int(end_ok)
    return score, order_ok, print_ok, end_ok


def _check_print_basics_score(text: str) -> tuple[int, bool, bool, bool]:
    t = _norm_text(text)
    print_ok = "print" in t
    output_ok = _has_any(
        t,
        [
            "вывод",
            "консоль",
            "показыва",
            "печата",
            "на экран",
        ],
    )
    lines_ok = _has_any(
        t,
        [
            "новая строк",
            "каждый print",
            "каждым print",
            "несколько строк",
            "отдельной строк",
            "по строкам",
        ],
    )
    score = int(print_ok) + int(output_ok) + int(lines_ok)
    return score, print_ok, output_ok, lines_ok


def _heuristic_check_explanation_status(fields: dict[str, Any] | None) -> str | None:
    if not isinstance(fields, dict):
        return None
    lesson_id = str(fields.get("lessonId") or "").strip()
    current = str(fields.get("explanation") or "").strip()
    previous = str(fields.get("previousExplanation") or "").strip()
    source = str(fields.get("source") or "").strip().lower()
    combined = (previous + "\n" + current).strip() if source == "mentor_chat_followup" else current
    if not combined:
        return None
    if _negates_print_meaning(combined):
        return "failed"
    score, order_ok, print_ok, end_ok = _check_rubric_score(combined)
    combined_norm = _norm_text(combined)
    if lesson_id == "01_python_execution" and order_ok and end_ok and "print" in combined_norm:
        return "passed"
    if lesson_id == "02_print_basics":
        pb_score, pb_print_ok, pb_output_ok, pb_lines_ok = _check_print_basics_score(combined)
        if pb_print_ok and pb_output_ok and pb_lines_ok:
            return "passed"
        if pb_score >= 2:
            return "partial"
    if score >= 2:
        return "passed"
    if score == 1:
        return "partial"
    return None


def parse_check_explanation_reply(raw: str) -> tuple[str, str, int | None]:
    """
    Возвращает (status passed|partial|failed, message, suggestedLine).
    """
    text = (raw or "").strip()
    if not text:
        return "failed", "Пустой ответ модели.", None
    candidate = text
    m = _JSON_FENCE.search(text)
    if m:
        candidate = m.group(1).strip()
    try:
        obj = json.loads(candidate)
        if isinstance(obj, dict):
            st = str(obj.get("status") or "").strip().lower()
            if st not in _CHECK_STATUS_OK:
                st = _infer_check_status_from_message(str(obj.get("message") or ""))
            msg = str(obj.get("message") or "").strip() or text
            line = _parse_suggested_line(obj)
            return st if st in _CHECK_STATUS_OK else "partial", msg, line
    except (json.JSONDecodeError, TypeError, ValueError):
        pass
    msg, line = parse_mentor_model_reply(raw)
    return _infer_check_status_from_message(msg), msg, line


def build_tutor_bridge_response(
    action: str,
    raw_model: str,
    fields: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Формирует объект ответа для JS/Qt bridge после ответа модели."""
    if action == "check_explanation":
        status, msg, line = parse_check_explanation_reply(raw_model)
        hst = _heuristic_check_explanation_status(fields)
        if hst == "passed" and status != "passed":
            status = "passed"
            msg = "Принято: объяснение верное, смысл урока передан понятными словами."
        elif hst == "failed" and status == "passed":
            status = "failed"
        return {
            "ok": True,
            "message": msg,
            "kind": action,
            "suggestedLine": line,
            "explanationStatus": status,
        }
    # Workspace-first contract: allow suggestedActions + hint.
    msg, actions, hint = parse_workspace_model_reply(raw_model)
    line = None
    if hint and isinstance(hint.get("line"), int) and int(hint["line"]) > 0:
        line = int(hint["line"])
    return {
        "ok": True,
        "message": msg,
        "kind": action,
        "suggestedLine": line,
        "suggestedActions": actions,
        "hint": hint,
    }
