from __future__ import annotations

import json
import re
from functools import partial
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QObject, Qt, QThread, QUrl, pyqtSignal, pyqtSlot
from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QCloseEvent, QPainterPath, QRegion
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.ai.client import AIClient
from app.ai.mentor_actions import (
    build_mentor_system_prompt,
    build_tutor_bridge_response,
    build_user_message_for_action,
)
from app.ai.provider_catalog import PROVIDER_ORDER, provider_catalog_for_bridge
from app.ai.providers import PROVIDERS
from app.ai.tutor_context import build_tutor_context_bundle
from app.runtime.code_runner import CodeRunner
from app.data_paths import kody_user_data_dir
from app.storage.config import AppConfig, infer_provider_and_model_if_needed
from app.storage.database import Database
from app.storage.models import Config

try:
    from PyQt6.QtWebChannel import QWebChannel
    from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings
    from PyQt6.QtWebEngineWidgets import QWebEngineView

    WEB_MAIN_AVAILABLE = True
except ImportError:
    WEB_MAIN_AVAILABLE = False

_ALLOWED_AI_PROVIDERS = frozenset(
    pid for pid in PROVIDER_ORDER if pid in PROVIDERS
)

class _TutorHttpWorker(QObject):
    """Сетевой вызов AI в отдельном потоке (не блокирует GUI Qt)."""

    finished = pyqtSignal(str, str)

    def __init__(
        self,
        request_id: str,
        cfg: Config,
        system: str,
        user_msg: str,
        action: str,
        request_fields: dict[str, object] | None = None,
    ) -> None:
        super().__init__()
        self._request_id = request_id
        self._cfg = cfg
        self._system = system
        self._user_msg = user_msg
        self._action = action
        self._request_fields = request_fields if isinstance(request_fields, dict) else {}

    @pyqtSlot()
    def process(self) -> None:
        try:
            client = AIClient(self._cfg)
            raw = client.send_message(
                [{"role": "user", "content": self._user_msg}],
                self._system,
            )
            payload = build_tutor_bridge_response(
                self._action,
                raw,
                self._request_fields,
            )
            self.finished.emit(
                self._request_id,
                json.dumps(payload, ensure_ascii=False),
            )
        except Exception:
            self.finished.emit(
                self._request_id,
                json.dumps(
                    {
                        "ok": False,
                        "code": "ai_error",
                        "message": "Не удалось получить ответ Kody. Проверь модель и ключ.",
                    },
                    ensure_ascii=False,
                ),
            )


def _mask_api_key(key: str) -> tuple[bool, str]:
    k = (key or "").strip()
    if not k:
        return False, ""
    if len(k) <= 12:
        return True, str(k[:3]) + "…" + str(k[-2:] if len(k) > 5 else "")
    return True, str(k[:10]) + "…" + str(k[-4:])


class KodyWebMainBridge(QObject):
    """QWebChannel-объект `kodyBridge` для главного окна web-shell."""

    # requestId, responseJson — см. startTutorRequest; v1.2: можно добавить tutorChunk(requestId, chunk).
    tutorFinished = pyqtSignal(str, str)

    def __init__(
        self,
        db: Database,
        data_dir: Path,
        app_cfg: AppConfig,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._db = db
        self._data_dir = Path(data_dir)
        self._progress_path = self._data_dir / ".kody_web_lesson_progress.json"
        self._workspace_state_path = self._data_dir / "workspace_state.json"
        self._learning_map_path = self._data_dir / "learning_map.json"
        self._chat_history_path = self._data_dir / "chat_history.json"
        self._app_cfg = app_cfg
        # request_id -> {"thread": QThread, "worker": _TutorHttpWorker} — не даём GC уничтожать поток до finished.
        self._tutor_jobs: dict[str, dict[str, object]] = {}

    def _read_workspace_state_text(self) -> str:
        try:
            if not self._workspace_state_path.is_file():
                return ""
            return self._workspace_state_path.read_text(encoding="utf-8")
        except OSError:
            return ""

    def _write_workspace_state_text(self, text: str) -> None:
        try:
            self._workspace_state_path.parent.mkdir(parents=True, exist_ok=True)
            self._workspace_state_path.write_text(text or "", encoding="utf-8")
        except OSError:
            pass

    def _read_learning_map_text(self) -> str:
        try:
            if not self._learning_map_path.is_file():
                return ""
            return self._learning_map_path.read_text(encoding="utf-8")
        except OSError:
            return ""

    def _write_learning_map_text(self, text: str) -> None:
        try:
            self._learning_map_path.parent.mkdir(parents=True, exist_ok=True)
            self._learning_map_path.write_text(text or "", encoding="utf-8")
        except OSError:
            pass

    def _read_chat_history_text(self) -> str:
        try:
            if not self._chat_history_path.is_file():
                return ""
            return self._chat_history_path.read_text(encoding="utf-8")
        except OSError:
            return ""

    def _write_chat_history_text(self, text: str) -> None:
        try:
            self._chat_history_path.parent.mkdir(parents=True, exist_ok=True)
            self._chat_history_path.write_text(text or "", encoding="utf-8")
        except OSError:
            pass

    def shutdown_tutor_jobs(self) -> None:
        """Корректно остановить фоновые запросы наставника (закрытие окна)."""
        jobs = list(self._tutor_jobs.items())
        self._tutor_jobs.clear()
        for _rid, bundle in jobs:
            th = bundle.get("thread")
            if isinstance(th, QThread) and th.isRunning():
                th.quit()
                th.wait(2000)

    def _tutor_thread_finished_cleanup(self, rid: str) -> None:
        self._tutor_jobs.pop(str(rid or "").strip(), None)

    # --- код и состояние UI ---

    @pyqtSlot(str, str, result=str)
    def runCode(self, code: str, stdin_text: str) -> str:
        st = (stdin_text or "").strip()
        stdin_kw: str | None = st if st else None
        r = CodeRunner.run(code or "", stdin_kw)
        ok = bool(r.get("success"))
        return json.dumps(
            {
                "success": ok,
                "stdout": str(r.get("stdout", "") or ""),
                "stderr": str(r.get("stderr", "") or ""),
                "timeout": bool(r.get("timeout")),
            },
            ensure_ascii=False,
        )

    @pyqtSlot(result=str)
    def loadWorkspaceState(self) -> str:
        raw = (self._read_workspace_state_text() or "").strip()
        if not raw:
            return json.dumps({"ok": True, "state": ""}, ensure_ascii=False)
        try:
            parsed: Any = json.loads(raw)
            if not isinstance(parsed, dict):
                return json.dumps({"ok": True, "state": ""}, ensure_ascii=False)
            return json.dumps({"ok": True, "state": raw}, ensure_ascii=False)
        except Exception:
            return json.dumps({"ok": True, "state": ""}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def saveWorkspaceState(self, payload: str) -> str:
        try:
            parsed: Any = json.loads(payload or "{}")
            if not isinstance(parsed, dict):
                return json.dumps({"ok": False, "message": "invalid_payload"}, ensure_ascii=False)
            self._write_workspace_state_text(json.dumps(parsed, ensure_ascii=False))
            return json.dumps({"ok": True}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def loadLearningMap(self) -> str:
        raw = (self._read_learning_map_text() or "").strip()
        if not raw:
            return json.dumps({"ok": True, "map": ""}, ensure_ascii=False)
        try:
            parsed: Any = json.loads(raw)
            if not isinstance(parsed, dict):
                return json.dumps({"ok": True, "map": ""}, ensure_ascii=False)
            return json.dumps({"ok": True, "map": raw}, ensure_ascii=False)
        except Exception:
            return json.dumps({"ok": True, "map": ""}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def saveLearningMap(self, payload: str) -> str:
        try:
            parsed: Any = json.loads(payload or "{}")
            if not isinstance(parsed, dict):
                return json.dumps({"ok": False, "message": "invalid_payload"}, ensure_ascii=False)
            self._write_learning_map_text(json.dumps(parsed, ensure_ascii=False))
            return json.dumps({"ok": True}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def loadChatHistory(self) -> str:
        raw = (self._read_chat_history_text() or "").strip()
        if not raw:
            return json.dumps({"ok": True, "history": ""}, ensure_ascii=False)
        try:
            parsed: Any = json.loads(raw)
            if not isinstance(parsed, list):
                return json.dumps({"ok": True, "history": ""}, ensure_ascii=False)
            return json.dumps({"ok": True, "history": raw}, ensure_ascii=False)
        except Exception:
            return json.dumps({"ok": True, "history": ""}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def saveChatHistory(self, payload: str) -> str:
        try:
            parsed: Any = json.loads(payload or "[]")
            if not isinstance(parsed, list):
                return json.dumps({"ok": False, "message": "invalid_payload"}, ensure_ascii=False)
            safe: list[object] = []
            for it in parsed[:80]:
                if isinstance(it, dict):
                    safe.append(it)
            self._write_chat_history_text(json.dumps(safe, ensure_ascii=False))
            return json.dumps({"ok": True}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def clearWorkspaceState(self) -> str:
        self._write_workspace_state_text("")
        return json.dumps({"ok": True}, ensure_ascii=False)

    def _prepare_tutor_ai(
        self, data: dict[str, object]
    ) -> tuple[str | None, Config | None, str | None, str | None, str | None]:
        """(instant_json, cfg, system, user_msg, action). Если instant_json не None — сеть не нужна."""
        action = str(data.get("action") or "").strip()
        if action not in (
            "workspace_question",
            "explain_code",
            "explain_error",
            "check_understanding",
            "suggest_practice_task",
            "organize_learning_map",
            "hint",
            "wrong_predict",
            "check_explanation",
            "lesson_question",
        ):
            return (
                json.dumps(
                    {
                        "ok": False,
                        "code": "bad_action",
                        "message": "Неизвестное действие.",
                    },
                    ensure_ascii=False,
                ),
                None,
                None,
                None,
                None,
            )

        cfg = infer_provider_and_model_if_needed(self._db.get_config())
        key = (cfg.api_key or "").strip()
        prov = (cfg.provider or "").strip().lower()
        if prov != "ollama" and not key:
            return (
                json.dumps(
                    {
                        "ok": False,
                        "code": "no_api_key",
                        "message": "AI-подсказки недоступны. Добавь API ключ в настройках.",
                    },
                    ensure_ascii=False,
                ),
                None,
                None,
                None,
                None,
            )

        bundle = build_tutor_context_bundle(self._db, None)
        tutor_text = str(bundle.get("contextText") or "")

        title = "Workspace"
        goal = ""
        allowed: list[str] = []
        forbidden: list[str] = []

        system = build_mentor_system_prompt(
            tutor_context_text=tutor_text,
            lesson_title=title,
            lesson_goal=goal,
            allowed=allowed,
            forbidden=forbidden,
            action=action,
        )
        user_msg = build_user_message_for_action(action, data)
        return None, cfg, system, user_msg, action

    @pyqtSlot(str, str)
    def startTutorRequest(self, request_id: str, payload: str) -> None:
        """Асинхронный наставник: HTTP в фоне, результат — сигнал tutorFinished(requestId, json)."""
        rid = (request_id or "").strip() or "0"
        try:
            data = json.loads(payload or "{}")
        except json.JSONDecodeError:
            self.tutorFinished.emit(
                rid,
                json.dumps(
                    {"ok": False, "code": "bad_payload", "message": "Некорректный запрос."},
                    ensure_ascii=False,
                ),
            )
            return

        if not isinstance(data, dict):
            self.tutorFinished.emit(
                rid,
                json.dumps(
                    {"ok": False, "code": "bad_payload", "message": "Некорректный запрос."},
                    ensure_ascii=False,
                ),
            )
            return

        instant, cfg, system, user_msg, action = self._prepare_tutor_ai(data)
        if instant is not None:
            self.tutorFinished.emit(rid, instant)
            return
        if cfg is None or system is None or user_msg is None or not action:
            self.tutorFinished.emit(
                rid,
                json.dumps(
                    {"ok": False, "code": "ai_error", "message": "Не удалось подготовить запрос."},
                    ensure_ascii=False,
                ),
            )
            return

        existing = self._tutor_jobs.get(rid)
        if existing:
            ex_th = existing.get("thread")
            if isinstance(ex_th, QThread) and ex_th.isRunning():
                self.tutorFinished.emit(
                    rid,
                    json.dumps(
                        {
                            "ok": False,
                            "code": "busy",
                            "message": "Предыдущий запрос Kody ещё выполняется. Подожди ответа.",
                        },
                        ensure_ascii=False,
                    ),
                )
                return
            self._tutor_jobs.pop(rid, None)

        thread = QThread(self)
        worker = _TutorHttpWorker(rid, cfg, system, user_msg, action, data)
        self._tutor_jobs[rid] = {"thread": thread, "worker": worker}
        worker.moveToThread(thread)
        thread.started.connect(worker.process)
        worker.finished.connect(self._relay_tutor_finished)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(partial(self._tutor_thread_finished_cleanup, rid))
        thread.finished.connect(thread.deleteLater)
        thread.start()

    @pyqtSlot(str, str)
    def _relay_tutor_finished(self, request_id: str, response_json: str) -> None:
        self.tutorFinished.emit(request_id, response_json)

    def _snapshot_initial_state_payload(self, bridge: str) -> dict[str, object]:
        prof = self._db.get_profile_always()
        streak_val = 0
        try:
            streak_val = int(self._db.get_streak())
        except Exception:
            streak_val = 0
        streak_label = ""
        cfg = self._db.get_config()
        goal = str(prof.goal or "").strip()
        cfg = infer_provider_and_model_if_needed(cfg)
        return {
            "locale": "ru",
            "userName": (prof.name or "").strip() or "Студент",
            "trackGoal": goal,
            "learningLevel": str(prof.level or "").strip(),
            "learningStyle": str(prof.style or "").strip(),
            "streakLabel": streak_label,
            "streakDays": streak_val,
            "currentLessonId": "",
            "provider": (cfg.provider or "unknown").strip() or "unknown",
            "model": str(cfg.model or ""),
            "theme": cfg.theme if cfg.theme in ("dark", "light") else "dark",
            "language": cfg.language if cfg.language else "ru",
            "useWebMain": bool(cfg.use_web_main),
            "bridge": bridge,
        }

    @pyqtSlot(result=str)
    def getInitialState(self) -> str:
        try:
            payload = self._snapshot_initial_state_payload("connected")
            return json.dumps(payload, ensure_ascii=False)
        except Exception as exc:
            return json.dumps(
                {
                    "locale": "ru",
                    "userName": "Студент",
                    "trackGoal": "",
                    "streakLabel": "",
                    "streakDays": 0,
                    "currentLessonId": "",
                    "provider": "unknown",
                    "model": "",
                    "theme": "dark",
                    "language": "ru",
                    "useWebMain": True,
                    "bridge": "connected",
                    "learningLevel": "",
                    "learningStyle": "",
                    "error": str(exc),
                },
                ensure_ascii=False,
            )

    @pyqtSlot(result=str)
    def getProviderCatalog(self) -> str:
        """Единый каталог провайдеров и пресетов моделей (как в онбординге)."""
        try:
            return json.dumps(provider_catalog_for_bridge(), ensure_ascii=False)
        except Exception as exc:
            return json.dumps(
                {"ok": False, "message": str(exc), "providers": []},
                ensure_ascii=False,
            )

    @pyqtSlot(result=str)
    def getTutorContext(self) -> str:
        """Актуальный контекст для AI-наставника (workspace: профиль + конфиг)."""
        try:
            bundle = build_tutor_context_bundle(self._db, None)
            return json.dumps(bundle, ensure_ascii=False)
        except Exception as exc:
            return json.dumps(
                {"ok": False, "message": str(exc)},
                ensure_ascii=False,
            )

    @pyqtSlot(result=str)
    def getProfile(self) -> str:
        try:
            prof = self._db.get_profile_always()
            streak_val = int(self._db.get_streak())
            streak_label = ""
            return json.dumps(
                {
                    "ok": True,
                    "profile": {
                        "name": prof.name or "",
                        "goal": prof.goal or "",
                        "level": prof.level or "",
                        "learningStyle": prof.style or "",
                        "currentLessonId": "",
                        "streakDays": streak_val,
                        "streakLabel": streak_label,
                    },
                },
                ensure_ascii=False,
            )
        except Exception as exc:
            return json.dumps(
                {"ok": False, "message": str(exc)},
                ensure_ascii=False,
            )

    @pyqtSlot(str, result=str)
    def saveProfile(self, payload: str) -> str:
        try:
            data = json.loads(payload or "{}")
            if not isinstance(data, dict):
                return json.dumps({"ok": False, "message": "invalid_payload"}, ensure_ascii=False)
            kw: dict[str, object] = {}
            if "name" in data:
                kw["name"] = data.get("name")
            if "goal" in data:
                kw["goal"] = data.get("goal")
            if "level" in data:
                kw["level"] = data.get("level")
            if "learningStyle" in data:
                kw["style"] = data.get("learningStyle")
            self._db.merge_profile_updates(**kw)
            return json.dumps({"ok": True}, ensure_ascii=False)
        except (json.JSONDecodeError, TypeError) as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def getSettings(self) -> str:
        try:
            cfg = infer_provider_and_model_if_needed(self._db.get_config())
            hk, masked = _mask_api_key(cfg.api_key or "")
            prov = (cfg.provider or "unknown").strip() or "unknown"
            ollama = prov.lower() == "ollama"
            return json.dumps(
                {
                    "ok": True,
                    "settings": {
                        "provider": prov,
                        "model": str(cfg.model or ""),
                        "theme": cfg.theme if cfg.theme in ("dark", "light") else "dark",
                        "language": cfg.language or "ru",
                        "useWebMain": bool(cfg.use_web_main),
                        "hasApiKey": hk,
                        "maskedApiKey": masked,
                        "requiresApiKey": not ollama,
                        "supportsKeyless": ollama,
                    },
                },
                ensure_ascii=False,
            )
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def saveSettings(self, payload: str) -> str:
        try:
            data = json.loads(payload or "{}")
            if not isinstance(data, dict):
                return json.dumps({"ok": False, "message": "invalid_payload"}, ensure_ascii=False)
            cfg = self._db.get_config()
            theme = data.get("theme")
            if isinstance(theme, str) and theme in ("dark", "light"):
                cfg.theme = theme
            lang = data.get("language")
            if lang in ("ru", "en"):
                cfg.language = lang
            if "useWebMain" in data:
                cfg.use_web_main = bool(data.get("useWebMain"))
            cfg = infer_provider_and_model_if_needed(cfg)
            self._db.save_config(cfg)
            self._app_cfg.load(self._db)
            return json.dumps({"ok": True}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def getAiConnection(self) -> str:
        try:
            cfg = infer_provider_and_model_if_needed(self._db.get_config())
            hk, masked = _mask_api_key(cfg.api_key or "")
            prov = (cfg.provider or "unknown").strip() or "unknown"
            ollama = prov.lower() == "ollama"
            return json.dumps(
                {
                    "ok": True,
                    "provider": prov,
                    "model": str(cfg.model or ""),
                    "hasApiKey": hk,
                    "maskedApiKey": masked,
                    "requiresApiKey": not ollama,
                    "supportsKeyless": ollama,
                },
                ensure_ascii=False,
            )
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    def _normalize_provider_slug(self, raw: str, fallback: str) -> str:
        s = (raw or "").strip().lower()
        if s in _ALLOWED_AI_PROVIDERS:
            return s
        fb = (fallback or "openrouter").strip().lower()
        return fb if fb in _ALLOWED_AI_PROVIDERS else "openrouter"

    @pyqtSlot(str, result=str)
    def saveAiConnection(self, payload: str) -> str:
        """Сохраняет provider/model и при необходимости API-ключ (полный ключ только на входе, не в ответах)."""
        try:
            data = json.loads(payload or "{}")
            if not isinstance(data, dict):
                return json.dumps({"ok": False, "message": "invalid_payload"}, ensure_ascii=False)
            cfg0 = self._db.get_config()
            theme = cfg0.theme if cfg0.theme in ("dark", "light") else "dark"
            language = cfg0.language or "ru"
            uwm = bool(cfg0.use_web_main)
            clear_key = bool(data.get("clearApiKey"))

            want_provider = self._normalize_provider_slug(
                str(data.get("provider") or ""),
                str(cfg0.provider or "openrouter"),
            )
            model_in = data.get("model")
            new_model = (
                str(model_in).strip()
                if isinstance(model_in, str)
                else str(cfg0.model or "")
            )

            if clear_key:
                merged = Config(
                    api_key="",
                    provider=want_provider,
                    model=new_model or cfg0.model,
                    theme=theme,
                    language=language,
                    use_web_main=uwm,
                    os_language_seeded=cfg0.os_language_seeded,
                )
                if want_provider == "ollama":
                    merged.provider = "ollama"
                    merged.api_key = ""
                    if not merged.model:
                        merged.model = "llama3"
                merged = infer_provider_and_model_if_needed(merged)
                self._db.save_config(merged)
                self._app_cfg.load(self._db)
                return json.dumps({"ok": True}, ensure_ascii=False)

            api_key = str(cfg0.api_key or "")
            if want_provider == "ollama":
                merged = Config(
                    api_key="",
                    provider="ollama",
                    model=new_model or cfg0.model or "llama3",
                    theme=theme,
                    language=language,
                    use_web_main=uwm,
                    os_language_seeded=cfg0.os_language_seeded,
                )
                merged = infer_provider_and_model_if_needed(merged)
                self._db.save_config(merged)
                self._app_cfg.load(self._db)
                return json.dumps({"ok": True}, ensure_ascii=False)

            if "apiKey" in data and isinstance(data.get("apiKey"), str):
                ak = str(data.get("apiKey") or "").strip()
                if ak:
                    api_key = ak

            merged = Config(
                api_key=api_key,
                provider=want_provider,
                model=new_model or cfg0.model,
                theme=theme,
                language=language,
                use_web_main=uwm,
                os_language_seeded=cfg0.os_language_seeded,
            )
            merged = infer_provider_and_model_if_needed(merged)
            self._db.save_config(merged)
            self._app_cfg.load(self._db)
            return json.dumps({"ok": True}, ensure_ascii=False)
        except (json.JSONDecodeError, TypeError) as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def clearApiKey(self) -> str:
        """Удаляет сохранённый API-ключ; провайдер и модель сохраняются (см. infer при пустом ключе)."""
        try:
            cfg0 = self._db.get_config()
            merged = Config(
                api_key="",
                provider=cfg0.provider,
                model=cfg0.model,
                theme=cfg0.theme if cfg0.theme in ("dark", "light") else "dark",
                language=cfg0.language or "ru",
                use_web_main=bool(cfg0.use_web_main),
                os_language_seeded=cfg0.os_language_seeded,
            )
            merged = infer_provider_and_model_if_needed(merged)
            self._db.save_config(merged)
            self._app_cfg.load(self._db)
            return json.dumps({"ok": True}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def resetLessonProgress(self, lesson_id: str) -> str:
        return json.dumps({"ok": True, "noop": True}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def resetAllWebProgress(self) -> str:
        try:
            self._write_progress_lessons({})
            return json.dumps({"ok": True}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def updateStreakOnActivity(self) -> str:
        try:
            self._db.record_streak_day()
            n = int(self._db.get_streak())
            return json.dumps({"ok": True, "streakDays": n}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "message": str(exc)}, ensure_ascii=False)

    # --- Web progress (legacy, kept minimal) ---

    @pyqtSlot(str)
    def saveProgress(self, payload: str) -> None:
        """Совместимость: перезаписывает файл целиком."""
        try:
            self._progress_path.write_text(payload or "{}", encoding="utf-8")
        except OSError:
            pass

    @pyqtSlot(result=str)
    def loadProgress(self) -> str:
        try:
            if self._progress_path.is_file():
                return self._progress_path.read_text(encoding="utf-8")
        except OSError:
            pass
        return "{}"

    def _progress_lessons_blob(self) -> dict[str, dict]:
        try:
            if not self._progress_path.is_file():
                return {}
            raw = json.loads(self._progress_path.read_text(encoding="utf-8") or "{}")
        except (OSError, json.JSONDecodeError):
            return {}

        if isinstance(raw, dict) and isinstance(raw.get("lessons"), dict):
            return {
                str(k): (v if isinstance(v, dict) else {}) for k, v in raw["lessons"].items()
            }

        return {}

    def _write_progress_lessons(self, lessons: dict[str, dict]) -> None:
        try:
            self._progress_path.parent.mkdir(parents=True, exist_ok=True)
            self._progress_path.write_text(
                json.dumps({"lessons": lessons}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    # --- curriculum / lessons ---

    @pyqtSlot(result=str)
    def getCurriculum(self) -> str:
        return json.dumps({"ok": False, "error": "no_lessons"}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def getLesson(self, lesson_id: str) -> str:
        return json.dumps({"ok": False, "error": "no_lessons"}, ensure_ascii=False)

    @pyqtSlot(result=str)
    def getCurrentLessonId(self) -> str:
        return json.dumps({"lessonId": ""}, ensure_ascii=False)

    @pyqtSlot(str)
    def setCurrentLessonId(self, lesson_id: str) -> None:
        return

    @pyqtSlot(str, str)
    def saveLessonProgress(self, lesson_id: str, payload: str) -> None:
        return

    @pyqtSlot(str, result=str)
    def loadLessonProgress(self, lesson_id: str) -> str:
        return "{}"


class WebMainWindow(QMainWindow):
    """Главное окно Kody поверх локального React/Vite dist + QWebChannel."""

    def __init__(
        self,
        db: Database,
        config: AppConfig,
        parent: QWidget | None = None,
    ) -> None:
        if not WEB_MAIN_AVAILABLE:
            raise RuntimeError("PyQt6-WebEngine не установлен")
        super().__init__(parent)
        self._db = db
        self._cfg = config
        self._root = Path(__file__).resolve().parents[2]
        self._data_dir = kody_user_data_dir()
        dist_index = self._root / "app" / "web" / "dist" / "index.html"

        self.setWindowTitle("Kody")
        self.resize(1360, 860)

        self._view = QWebEngineView(self)
        self._view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.setCentralWidget(self._view)

        s = self._view.settings()
        s.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        s.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        # Required for autosave/restore in file:// Web UI (localStorage).
        try:
            s.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        except Exception:
            pass
        try:
            s.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False)
        except Exception:
            pass

        # Ensure storage is persistent between app launches.
        try:
            storage_dir = (self._data_dir / "web_profile").resolve()
            storage_dir.mkdir(parents=True, exist_ok=True)
            profile: QWebEngineProfile = self._view.page().profile()
            profile.setPersistentStoragePath(str(storage_dir))
            profile.setCachePath(str(storage_dir))
            try:
                profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
                profile.clearHttpCache()
            except Exception:
                pass
        except Exception:
            pass

        self._bridge = KodyWebMainBridge(db, self._data_dir, self._cfg, self)
        ch = QWebChannel(self._view.page())
        self._view.page().setWebChannel(ch)
        ch.registerObject("kodyBridge", self._bridge)

        if not dist_index.is_file():
            QMessageBox.critical(
                self,
                "Kody Web",
                "Не найден app/web/dist/index.html.\n"
                "Собери фронтенд из папки app/web командой:\n"
                "  npm install\n"
                "  npm run build",
            )
            return

        url = QUrl.fromLocalFile(str(dist_index.resolve()))
        try:
            # Cache-bust for file:// + QtWebEngine aggressive caching.
            ts = int(dist_index.stat().st_mtime)
            url.setQuery(f"v={ts}")
        except Exception:
            pass
        self._view.load(url)

    def closeEvent(self, event: QCloseEvent) -> None:
        # QtWebEngine runs JS asynchronously; to show a native "save changes?" dialog
        # we need to ignore the first close event and complete the flow in a callback.
        if getattr(self, "_skip_close_prompt", False):
            try:
                self._bridge.shutdown_tutor_jobs()
            except Exception:
                pass
            super().closeEvent(event)
            return

        event.ignore()

        def _after_dirty_check(result: object) -> None:
            dirty = bool(result)
            if not dirty:
                self._skip_close_prompt = True
                self.close()
                return

            choice = _CloseConfirmDialog(parent=self).run()
            if choice == "cancel":
                return
            if choice == "discard":
                try:
                    self._view.page().runJavaScript(
                        "window.kodyAppState && window.kodyAppState.clearWorkspaceState && window.kodyAppState.clearWorkspaceState()"
                    )
                except Exception:
                    pass
            self._skip_close_prompt = True
            self.close()

        try:
            self._view.page().runJavaScript(
                "window.kodyAppState && window.kodyAppState.hasUnsavedChanges && window.kodyAppState.hasUnsavedChanges()",
                _after_dirty_check,
            )
        except Exception:
            # If JS isn't available for any reason, don't block close.
            self._skip_close_prompt = True
            self.close()


class _CloseConfirmDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._choice: str = "cancel"
        self._radius = 18

        self.setWindowTitle("Kody")
        self.setModal(True)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        # Fully custom chrome (no native titlebar).
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setMinimumWidth(520)

        root = QFrame(self)
        root.setObjectName("kodyCloseRoot")
        root.setFrameShape(QFrame.Shape.NoFrame)

        title = QLabel("Сохранить изменения?", root)
        title.setObjectName("kodyCloseTitle")
        subtitle = QLabel(
            "Код во вкладках будет восстановлен при следующем запуске.",
            root,
        )
        subtitle.setObjectName("kodyCloseSubtitle")
        subtitle.setWordWrap(True)

        btn_save = QPushButton("Сохранить", root)
        btn_save.setObjectName("kodyBtnPrimary")
        btn_discard = QPushButton("Не сохранять", root)
        btn_discard.setObjectName("kodyBtnDanger")
        btn_cancel = QPushButton("Отмена", root)
        btn_cancel.setObjectName("kodyBtnGhost")

        btn_save.clicked.connect(lambda: self._finish("save"))
        btn_discard.clicked.connect(lambda: self._finish("discard"))
        btn_cancel.clicked.connect(lambda: self._finish("cancel"))

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 0, 0, 0)
        btn_row.setSpacing(10)
        btn_row.addWidget(btn_save)
        btn_row.addWidget(btn_discard)
        btn_row.addWidget(btn_cancel)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(10)
        layout.addLayout(btn_row)

        outer = QVBoxLayout(self)
        # No outer frame/margins: avoid "window in window".
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(root)

        btn_save.setDefault(True)
        btn_save.setAutoDefault(True)

        self.setStyleSheet(
            """
            QDialog {
              background: transparent;
              border: 0;
            }
            #kodyCloseRoot {
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(20, 24, 33, 0.98),
                stop:1 rgba(13, 16, 22, 0.98)
              );
              border: 1px solid rgba(60, 70, 88, 0.55);
              border-radius: 18px;
            }
            #kodyCloseTitle {
              color: #f4f4f5;
              font-size: 16px;
              font-weight: 800;
              background: transparent;
            }
            #kodyCloseSubtitle {
              color: rgba(224, 224, 224, 0.70);
              font-size: 12px;
              line-height: 1.35;
              background: transparent;
            }
            QLabel {
              background: transparent;
            }
            QPushButton {
              min-height: 36px;
              padding: 0 14px;
              border-radius: 10px;
              font-weight: 800;
              color: #e7e7ea;
              background: rgba(255,255,255,0.03);
              border: 1px solid rgba(255,255,255,0.08);
            }
            QPushButton:hover {
              background: rgba(255,255,255,0.05);
              border-color: rgba(255,255,255,0.14);
            }
            QPushButton:pressed {
              background: rgba(255,255,255,0.04);
            }
            #kodyBtnPrimary {
              color: #ffffff;
              border: 1px solid rgba(82, 164, 255, 0.55);
              background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(28, 143, 220, 1.0),
                stop:1 rgba(0, 122, 204, 1.0)
              );
            }
            #kodyBtnPrimary:hover {
              border-color: rgba(120, 190, 255, 0.75);
            }
            #kodyBtnDanger {
              color: #ffd9d9;
              border: 1px solid rgba(244, 113, 116, 0.45);
              background: rgba(244, 113, 116, 0.10);
            }
            #kodyBtnDanger:hover {
              border-color: rgba(244, 113, 116, 0.70);
              background: rgba(244, 113, 116, 0.14);
            }
            #kodyBtnGhost {
              color: rgba(224, 224, 224, 0.85);
              border: 1px solid rgba(255,255,255,0.06);
              background: rgba(255,255,255,0.02);
            }
            #kodyBtnGhost:hover {
              background: rgba(255,255,255,0.04);
              border-color: rgba(255,255,255,0.10);
            }
            """
        )

    def showEvent(self, event) -> None:  # type: ignore[override]
        super().showEvent(event)
        self._update_mask()

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        self._update_mask()

    def _update_mask(self) -> None:
        # Ensure the translucent, frameless window is clipped to rounded corners.
        rect = self.rect()
        if rect.isNull():
            return
        path = QPainterPath()
        path.addRoundedRect(QRectF(rect), float(self._radius), float(self._radius))
        region = QRegion(path.toFillPolygon().toPolygon())
        self.setMask(region)

    def _finish(self, choice: str) -> None:
        self._choice = choice
        self.accept()

    def run(self) -> str:
        self.exec()
        return self._choice
