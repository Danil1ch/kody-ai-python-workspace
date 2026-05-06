from __future__ import annotations

import json
from typing import Any

import requests
from PyQt6.QtCore import QThread, pyqtSignal

from app.ai.providers import PROVIDERS
from app.storage.models import Config


class AIClient:
    """HTTP client for tutor models; blocking calls only from :class:`AIWorker`."""

    def __init__(self, config: Config, timeout_seconds: float = 30.0) -> None:
        self._cfg = config
        self._timeout = timeout_seconds

    @property
    def config(self) -> Config:
        return self._cfg

    def send_message(self, messages: list[dict[str, str]], system_prompt: str) -> str:
        provider = self._cfg.provider.strip().lower() or "openrouter"
        if provider not in PROVIDERS:
            raise RuntimeError(f"Неизвестный провайдер: {provider}")
        spec = PROVIDERS[provider]
        model = self._cfg.model or str(spec["default_model"])
        key = self._cfg.api_key.strip()

        if provider == "ollama":
            out = self._chat_ollama(model, messages, system_prompt)
        elif provider == "anthropic":
            out = self._chat_anthropic(model, messages, system_prompt, key)
        elif provider == "google":
            out = self._chat_google(model, messages, system_prompt, key)
        elif provider == "cohere":
            out = self._chat_cohere(model, messages, system_prompt, key)
        else:
            out = self._chat_openai_like(provider, model, messages, system_prompt, key)
        return out

    def test_connection(self) -> tuple[bool, str]:
        """Отправляет короткий запрос; ``True`` только если ответ содержит ``OK``."""
        try:
            msgs: list[dict[str, str]] = [{"role": "user", "content": 'Reply with exactly: OK'}]
            txt = self.send_message(msgs, "You are a test endpoint. Respond only with OK.")
            clean = txt.strip().upper()
            if "OK" in clean.replace(".", ""):
                return True, "OK"
            return False, f"Неожиданный ответ: {txt[:120]}"
        except Exception as e:  # noqa: BLE001 — surface to UI
            return False, str(e)

    # --- provider implementations ---

    def _headers_openai_like(self, provider: str, key: str) -> dict[str, str]:
        h = {"Content-Type": "application/json"}
        spec = PROVIDERS[provider]
        ah = str(spec.get("auth_header") or "")
        if ah and key.strip():
            prefix = str(spec.get("auth_prefix") or "")
            h[ah] = f"{prefix}{key}".strip()
        return h

    def _chat_openai_like(
        self,
        provider: str,
        model: str,
        messages: list[dict[str, str]],
        system_prompt: str,
        key: str,
    ) -> str:
        spec = PROVIDERS[provider]
        url = str(spec["base_url"])
        payload_msgs: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        payload_msgs.extend(messages)
        body: dict[str, Any] = {"model": model, "messages": payload_msgs, "temperature": 0.2}
        r = requests.post(
            url,
            headers=self._headers_openai_like(provider, key),
            data=json.dumps(body),
            timeout=self._timeout,
        )
        data = self._json_or_raise(r)
        choices = data.get("choices")
        if not choices:
            raise RuntimeError(data.get("error", data))
        msg = choices[0].get("message") or {}
        content = msg.get("content") or choices[0].get("text", "")
        if isinstance(content, list):
            text = "".join(
                part.get("text", "") for part in content if isinstance(part, dict)
            )
        else:
            text = str(content)
        text = text.strip()
        if not text:
            raise RuntimeError("Пустой ответ модели.")
        return text

    def _chat_anthropic(
        self,
        model: str,
        messages: list[dict[str, str]],
        system_prompt: str,
        api_key: str,
    ) -> str:
        if not api_key:
            raise RuntimeError("Для Anthropic нужен API-ключ.")
        out_msgs: list[dict[str, str]] = []
        for m in messages:
            role = m.get("role", "user")
            if role not in ("user", "assistant"):
                continue
            out_msgs.append({"role": role, "content": m.get("content", "")})
        body = {
            "model": model,
            "max_tokens": 2048,
            "system": system_prompt,
            "messages": out_msgs,
        }
        url = str(PROVIDERS["anthropic"]["base_url"])
        r = requests.post(
            url,
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            data=json.dumps(body),
            timeout=self._timeout,
        )
        data = self._json_or_raise(r)
        blocks = data.get("content") or []
        if not blocks:
            raise RuntimeError(data.get("error", data))
        text = "".join(b.get("text", "") for b in blocks if isinstance(b, dict))
        text = text.strip()
        if not text:
            raise RuntimeError("Пустой ответ Anthropic.")
        return text

    def _chat_google(
        self,
        model: str,
        messages: list[dict[str, str]],
        system_prompt: str,
        api_key: str,
    ) -> str:
        if not api_key:
            raise RuntimeError("Для Google Gemini нужен API-ключ.")
        tpl = str(PROVIDERS["google"]["base_url"])
        url = tpl.format(model=model)
        contents = self._gemini_contents(messages)
        body: dict[str, Any] = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": contents or [{"role": "user", "parts": [{"text": "Hello"}]}],
        }
        r = requests.post(
            url,
            headers={
                str(PROVIDERS["google"]["auth_header"]): api_key,
                "Content-Type": "application/json",
            },
            data=json.dumps(body),
            timeout=self._timeout,
        )
        data = self._json_or_raise(r)
        cands = data.get("candidates") or []
        if not cands:
            raise RuntimeError(data.get("error", data))
        parts = (cands[0].get("content") or {}).get("parts") or []
        texts = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        texts = texts.strip()
        if not texts:
            raise RuntimeError("Пустой ответ Gemini.")
        return texts

    def _gemini_contents(self, messages: list[dict[str, str]]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for m in messages:
            role = m.get("role", "user")
            gem_role = "user" if role == "user" else "model"
            out.append({"role": gem_role, "parts": [{"text": m.get("content", "")}]})
        return out

    def _chat_ollama(
        self,
        model: str,
        messages: list[dict[str, str]],
        system_prompt: str,
    ) -> str:
        msgs: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        msgs.extend(messages)
        url = str(PROVIDERS["ollama"]["base_url"])
        body = {"model": model, "messages": msgs, "stream": False}
        r = requests.post(
            url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(body),
            timeout=self._timeout,
        )
        data = self._json_or_raise(r)
        msg = data.get("message") or {}
        txt = msg.get("content") or ""
        txt = txt.strip()
        if not txt:
            raise RuntimeError(data.get("error", "Пустой ответ Ollama."))
        return txt

    def _chat_cohere(
        self,
        model: str,
        messages: list[dict[str, str]],
        system_prompt: str,
        api_key: str,
    ) -> str:
        if not api_key:
            raise RuntimeError("Для Cohere нужен API-ключ.")
        parts: list[str] = []
        parts.append(system_prompt.strip())
        for m in messages:
            tag = "User" if m.get("role") == "user" else "Assistant"
            parts.append(f"{tag}: {m.get('content', '').strip()}")
        combined = "\n\n".join(p for p in parts if p)
        url = str(PROVIDERS["cohere"]["base_url"])
        body = {
            "model": model,
            "message": combined,
            "temperature": 0.2,
        }
        hdr = {"Content-Type": "application/json"}
        hdr[str(PROVIDERS["cohere"]["auth_header"])] = (
            f'{PROVIDERS["cohere"]["auth_prefix"]}{api_key}'
        ).replace("Bearer Bearer", "Bearer")
        r = requests.post(url, headers=hdr, data=json.dumps(body), timeout=self._timeout)
        data = self._json_or_raise(r)
        txt = str(data.get("text") or data.get("message") or "").strip()
        if not txt and data.get("chat_history"):
            txt = str(data).strip()
        if not txt:
            raise RuntimeError(data.get("message", data))
        return txt

    def _json_or_raise(self, r: requests.Response) -> dict[str, Any]:
        try:
            data = r.json()
        except Exception as e:  # noqa: BLE001
            r.raise_for_status()
            raise RuntimeError(f"Некорректный JSON ответа: {e}") from e
        if r.status_code >= 400:
            err = data.get("error")
            if isinstance(err, dict):
                msg = err.get("message") or err
            else:
                msg = err or data
            raise RuntimeError(str(msg))
        return data


class AIWorker(QThread):
    """Runs :meth:`AIClient.send_message` off the GUI thread."""

    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    thinking_started = pyqtSignal()

    def __init__(
        self,
        client: AIClient,
        messages: list[dict[str, str]],
        system_prompt: str,
        parent: QThread | None = None,
    ) -> None:
        super().__init__(parent)
        self._client = client
        self._messages = messages
        self._system = system_prompt

    def run(self) -> None:  # type: ignore[override]
        self.thinking_started.emit()
        try:
            text = self._client.send_message(self._messages, self._system)
            self.response_ready.emit(text)
        except Exception as e:  # noqa: BLE001
            self.error_occurred.emit(str(e))
