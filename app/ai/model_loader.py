"""
Динамическая загрузка списков моделей для онбординга (urllib, без requests).

Провайдеры с live API: OpenRouter, DeepSeek, OpenAI, Groq, Ollama.
Остальные — статические списки из STATIC_MODELS.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Literal

ProviderKeyState = Literal["ok", "ambiguous", "no_key", "unknown"]

# Для ключей вида sk-... без однозначного префикса — пользователь выбирает вручную.
AMBIGUOUS_OAI_PROVIDERS: tuple[str, ...] = ("openai", "deepseek", "mistral", "cohere")

STATIC_MODELS: dict[str, list[str]] = {
    "openrouter": [
        "deepseek/deepseek-v4-flash",
        "openrouter/free",
        "qwen/qwen3-coder:free",
        "qwen/qwen3-coder-30b-a3b-instruct",
        "anthropic/claude-haiku-4.5",
        "google/gemini-2.5-flash",
    ],
    "google": [
        "gemini-2.5-flash",
        "gemini-2.5-pro",
        "gemini-1.5-flash",
        "gemini-1.5-pro",
    ],
    "anthropic": [
        "claude-haiku-4.5",
        "claude-sonnet-4.5",
    ],
    "openai": [
        "gpt-4o-mini",
        "gpt-4o",
    ],
    "deepseek": [
        "deepseek-chat",
        "deepseek-reasoner",
    ],
    "groq": [
        "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile",
        "deepseek-r1-distill-llama-70b",
    ],
    "mistral": [
        "mistral-small-latest",
    ],
    "xai": [
        "grok-3-mini",
        "grok-3",
        "grok-beta",
    ],
    "ollama": [
        "llama3",
        "qwen2.5-coder",
        "mistral",
        "gemma2",
        "codellama",
    ],
    "cohere": [
        "command-r",
        "command-r-plus",
    ],
}

DEFAULT_MODELS: dict[str, str] = {
    "openrouter": "deepseek/deepseek-v4-flash",
    "google": "gemini-2.5-flash",
    "anthropic": "claude-haiku-4.5",
    "openai": "gpt-4o-mini",
    "deepseek": "deepseek-chat",
    "groq": "llama-3.3-70b-versatile",
    "mistral": "mistral-small-latest",
    "xai": "grok-3-mini",
    "ollama": "llama3",
    "cohere": "command-r",
}

# (url, (json_root_key, id_field_name))
LIVE_ENDPOINTS: dict[str, tuple[str, tuple[str, str]]] = {
    "openrouter": ("https://openrouter.ai/api/v1/models", ("data", "id")),
    "deepseek": ("https://api.deepseek.com/models", ("data", "id")),
    "openai": ("https://api.openai.com/v1/models", ("data", "id")),
    "groq": ("https://api.groq.com/openai/v1/models", ("data", "id")),
    "ollama": ("http://localhost:11434/api/tags", ("models", "name")),
}

_BANNED_PARTS = (
    "embedding",
    "embed",
    "image",
    "vision-only",
    "audio",
    "tts",
    "moderation",
    "rerank",
)

_HTTP_TIMEOUT_SEC = 8


def resolve_provider_from_key(api_key: str) -> tuple[str | None, ProviderKeyState]:
    """Возвращает (провайдер или None, состояние). sk-... без sk-or-v1 / sk-ant — ambiguous."""

    key = api_key.strip()
    if not key:
        return None, "no_key"
    if key.startswith("sk-or-v1-"):
        return "openrouter", "ok"
    if key.startswith("AIza"):
        return "google", "ok"
    if key.startswith("sk-ant-"):
        return "anthropic", "ok"
    if key.startswith("gsk_"):
        return "groq", "ok"
    if key.startswith("xai-"):
        return "xai", "ok"
    if key.startswith("sk-"):
        return None, "ambiguous"
    return None, "unknown"


def detect_provider_from_key(api_key: str) -> str | None:
    """Только однозначное определение; для sk-... и неизвестного — None."""

    prov, state = resolve_provider_from_key(api_key)
    return prov if state == "ok" else None


def get_fallback_models(provider: str) -> list[str]:
    return list(STATIC_MODELS.get(provider, []))


def get_default_model(provider: str) -> str:
    return DEFAULT_MODELS.get(provider, "")


def extract_models(payload: dict[str, object], root_key: str, id_key: str) -> list[str]:
    raw = payload.get(root_key)
    if not isinstance(raw, list):
        return []
    result: list[str] = []
    for item in raw:
        if isinstance(item, dict):
            mid = item.get(id_key)
            if isinstance(mid, str) and mid.strip():
                result.append(mid.strip())
    return result


def fetch_json(url: str, api_key: str | None = None, timeout: int = _HTTP_TIMEOUT_SEC) -> dict[str, object]:
    headers = {
        "Accept": "application/json",
        "User-Agent": "Kody/0.1",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read().decode("utf-8")
    parsed = json.loads(raw)
    return parsed if isinstance(parsed, dict) else {}


def filter_models(provider: str, models: list[str]) -> list[str]:
    seen: set[str] = set()
    filtered: list[str] = []
    for model in models:
        m = model.strip()
        low = m.lower()
        if not m or m in seen:
            continue
        if any(part in low for part in _BANNED_PARTS):
            continue
        seen.add(m)
        filtered.append(m)

    filtered_set = set(filtered)
    recommended = get_fallback_models(provider)
    ordered: list[str] = []
    for model in recommended:
        if model in filtered_set and model not in ordered:
            ordered.append(model)
    for model in filtered:
        if model not in ordered:
            ordered.append(model)
    return ordered


def fetch_models(provider: str, api_key: str = "") -> tuple[list[str], str, bool]:
    """Возвращает (список id моделей, источник, успешна ли live-загрузка)."""

    if provider not in LIVE_ENDPOINTS:
        return get_fallback_models(provider), "static", False

    url, (root_key, id_key) = LIVE_ENDPOINTS[provider]

    try:
        auth_key: str | None = None if provider == "ollama" else api_key.strip()
        payload = fetch_json(url, auth_key)
        models = extract_models(payload, root_key, id_key)
        models = filter_models(provider, models)
        if models:
            return models, "live", True
        fb = get_fallback_models(provider)
        return fb, "fallback_empty", False
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError):
        fb = get_fallback_models(provider)
        return fb, "fallback_error", False
    except Exception:
        fb = get_fallback_models(provider)
        return fb, "fallback_error", False
