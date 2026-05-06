from __future__ import annotations

from dataclasses import dataclass


@dataclass
class UserProfile:
    id: int = 1
    name: str = ""
    goal: str = ""
    level: str = ""
    style: str = ""
    language: str = "ru"
    interests: str = ""
    created_at: str = ""


@dataclass
class Mistake:
    topic: str
    error_type: str
    frequency: int = 1
    last_seen: str = ""


@dataclass
class Session:
    id: int = 0
    lesson_id: str = ""
    summary: str = ""
    created_at: str = ""


@dataclass
class Config:
    api_key: str = ""
    provider: str = "openrouter"
    model: str = "deepseek/deepseek-v4-flash"
    theme: str = "dark"
    language: str = "ru"
    use_web_main: bool = True
    #: True after first-run region-based language (or legacy equivalent) was written.
    os_language_seeded: bool = False
