from __future__ import annotations

from app.storage.database import Database
from app.storage.models import Config


class AppConfig:
    """Singleton holding :class:`Config`, persisted via SQLite."""

    _instance: AppConfig | None = None

    def __new__(cls) -> AppConfig:
        if cls._instance is None:
            inst = super().__new__(cls)
            inst.data = Config()
            cls._instance = inst
        return cls._instance

    def load(self, db: Database) -> None:
        """Load merged config row from DB and refresh ``self.data``."""
        self.data = db.get_config()
        merged = infer_provider_and_model_if_needed(self.data)
        self.data = merged

    def save(self, db: Database) -> None:
        """Persist ``self.data`` and write back to SQLite."""
        self.data = infer_provider_and_model_if_needed(self.data)
        db.save_config(self.data)


def infer_provider_from_key(api_key: str) -> str:
    """Infer API provider slug from secret prefix rules."""
    k = api_key.strip()
    if not k:
        return "ollama"
    if k.startswith("sk-or-v1-"):
        return "openrouter"
    if k.startswith("AIza"):
        return "google"
    if k.startswith("sk-ant-"):
        return "anthropic"
    if k.startswith("gsk_"):
        return "groq"
    if k.startswith("xai-"):
        return "xai"
    if k.startswith("sk-"):
        return "openai"
    return "openai"


def infer_provider_and_model_if_needed(cfg: Config) -> Config:
    """When a non-empty key implies a host, update ``provider``; Ollama stays keyless."""

    if not cfg.api_key.strip():
        if cfg.provider.lower() == "ollama":
            return Config(
                api_key="",
                provider="ollama",
                model=cfg.model or "llama3",
                theme=cfg.theme,
                language=cfg.language,
                use_web_main=cfg.use_web_main,
                os_language_seeded=cfg.os_language_seeded,
            )
        return cfg
    inferred = infer_provider_from_key(cfg.api_key)
    return Config(
        api_key=cfg.api_key,
        provider=inferred,
        model=cfg.model,
        theme=cfg.theme,
        language=cfg.language,
        use_web_main=cfg.use_web_main,
        os_language_seeded=cfg.os_language_seeded,
    )
