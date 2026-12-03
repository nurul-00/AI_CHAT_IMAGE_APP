"""Environment-backed settings for the API server."""

import os


def env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


OPENROUTER_API_KEY = env("OPENROUTER_API_KEY")
CHAT_MODEL = env("CHAT_MODEL", "google/gemini-flash-latest")
IMAGE_MODEL = env("IMAGE_MODEL", "google/gemini-2.5-flash-image")
OPENROUTER_SITE_URL = env("OPENROUTER_SITE_URL", "http://localhost:8000")
APP_TITLE = env("APP_TITLE", "AI Chat and Image Generator")
CORS_ORIGINS = [
    origin.strip()
    for origin in env(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:5173",
    ).split(",")
    if origin.strip()
]
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
