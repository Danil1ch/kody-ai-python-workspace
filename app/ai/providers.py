from __future__ import annotations

PROVIDERS: dict[str, dict[str, str | list[str]]] = {
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1/chat/completions",
        "default_model": "deepseek/deepseek-v4-flash",
        "models": [
            "deepseek/deepseek-v4-flash",
            "anthropic/claude-3.5-sonnet",
            "openai/gpt-4o",
            "google/gemini-pro",
        ],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer ",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1/chat/completions",
        "default_model": "gpt-4o-mini",
        "models": ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer ",
    },
    "anthropic": {
        "base_url": "https://api.anthropic.com/v1/messages",
        "default_model": "claude-3-5-haiku-20241022",
        "models": ["claude-3-5-haiku-20241022", "claude-3-5-sonnet-20241022"],
        "auth_header": "x-api-key",
        "auth_prefix": "",
    },
    "google": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "default_model": "gemini-1.5-flash",
        "models": ["gemini-1.5-flash", "gemini-1.5-pro"],
        "auth_header": "X-goog-api-key",
        "auth_prefix": "",
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1/chat/completions",
        "default_model": "llama-3.3-70b-versatile",
        "models": ["llama-3.3-70b-versatile", "mixtral-8x7b-32768"],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer ",
    },
    "deepseek": {
        "base_url": "https://api.deepseek.com/v1/chat/completions",
        "default_model": "deepseek-chat",
        "models": ["deepseek-chat", "deepseek-reasoner"],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer ",
    },
    "xai": {
        "base_url": "https://api.x.ai/v1/chat/completions",
        "default_model": "grok-beta",
        "models": ["grok-beta"],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer ",
    },
    "mistral": {
        "base_url": "https://api.mistral.ai/v1/chat/completions",
        "default_model": "mistral-small-latest",
        "models": ["mistral-small-latest", "mistral-medium-latest"],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer ",
    },
    "ollama": {
        "base_url": "http://localhost:11434/api/chat",
        "default_model": "llama3",
        "models": ["llama3", "codellama", "mistral"],
        "auth_header": "",
        "auth_prefix": "",
    },
    "cohere": {
        "base_url": "https://api.cohere.ai/v1/chat",
        "default_model": "command-r-plus",
        "models": ["command-r-plus", "command-r"],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer ",
    },
}
