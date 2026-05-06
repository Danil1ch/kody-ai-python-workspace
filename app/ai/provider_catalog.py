"""
Единый каталог провайдеров и пресетов моделей для онбординга и web-settings.

Списки моделей берутся из :mod:`app.ai.model_loader` (STATIC_MODELS / get_fallback_models),
чтобы не дублировать данные. Метки и порядок — здесь, синхронно с UI онбординга.
"""

from __future__ import annotations

from typing import Any

from app.ai.model_loader import get_default_model, get_fallback_models
from app.ai.providers import PROVIDERS

PROVIDER_ORDER: tuple[str, ...] = (
    "openrouter",
    "google",
    "deepseek",
    "openai",
    "anthropic",
    "groq",
    "mistral",
    "xai",
    "ollama",
    "cohere",
)

PROVIDER_LABELS: dict[str, str] = {
    "openrouter": "OpenRouter",
    "google": "Google AI Studio",
    "deepseek": "DeepSeek",
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "groq": "Groq",
    "mistral": "Mistral",
    "xai": "xAI",
    "ollama": "Ollama (локально)",
    "cohere": "Cohere",
}

# Подсказки для поля ключа (как в онбординге / web settings).
API_KEY_PLACEHOLDERS: dict[str, str] = {
    "openrouter": "sk-or-v1-...",
    "google": "AIza...",
    "deepseek": "sk-...",
    "openai": "sk-...",
    "anthropic": "sk-ant-...",
    "groq": "gsk_...",
    "mistral": "...",
    "xai": "xai-...",
    "ollama": "ключ не нужен",
    "cohere": "...",
}


def provider_requires_api_key(provider: str) -> bool:
    return (provider or "").strip().lower() != "ollama"


def provider_supports_keyless(provider: str) -> bool:
    return (provider or "").strip().lower() == "ollama"


def get_models_for_provider(provider: str) -> list[str]:
    return list(get_fallback_models(provider))


def get_default_model_for_provider(provider: str) -> str:
    d = (get_default_model(provider) or "").strip()
    if d:
        return d
    spec = PROVIDERS.get(provider)
    if isinstance(spec, dict):
        dm = spec.get("default_model")
        if isinstance(dm, str) and dm.strip():
            return dm.strip()
    models = get_fallback_models(provider)
    return models[0] if models else ""


def provider_catalog_entries() -> list[dict[str, Any]]:
    """Список провайдеров с моделями для JSON (getProviderCatalog)."""
    out: list[dict[str, Any]] = []
    for pid in PROVIDER_ORDER:
        if pid not in PROVIDERS:
            continue
        models = get_models_for_provider(pid)
        dm = get_default_model_for_provider(pid)
        out.append(
            {
                "id": pid,
                "label": PROVIDER_LABELS.get(pid, pid),
                "requiresApiKey": provider_requires_api_key(pid),
                "supportsKeyless": provider_supports_keyless(pid),
                "keyPlaceholder": API_KEY_PLACEHOLDERS.get(pid, "API ключ")
                or "ключ не нужен",
                "defaultModel": dm,
                "models": models,
            }
        )
    return out


def provider_catalog_for_bridge() -> dict[str, Any]:
    return {"ok": True, "providers": provider_catalog_entries()}
