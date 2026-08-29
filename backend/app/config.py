import os
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings


def _find_env_file() -> str:
    config_dir = Path(__file__).resolve().parent
    backend_dir = config_dir.parent
    project_root = backend_dir.parent
    for path in [project_root / ".env", backend_dir / ".env", config_dir / ".env"]:
        if path.is_file():
            return str(path)
    return str(project_root / ".env")


def _is_vercel() -> bool:
    return os.environ.get("VERCEL", "0") == "1"


def _default_database_url() -> str:
    # Vercel's filesystem is read-only except /tmp, so the SQLite database must
    # live there. Locally, keep the original relative path.
    if _is_vercel():
        return "sqlite+aiosqlite:////tmp/interview_prep.db"
    return "sqlite+aiosqlite:///./interview_prep.db"


class Settings(BaseSettings):
    DATABASE_URL: str = _default_database_url()
    SECRET_KEY: str = "dev-secret-key-change-in-production"

    CORS_ORIGINS: str = "*"

    # Code execution sandbox limits
    EXECUTION_TIMEOUT_MS: int = 3000
    EXECUTION_MEMORY_MB: int = 64
    EXECUTION_MAX_OUTPUT_CHARS: int = 20000
    NODE_PATH: str = "node"

    QUIZ_DEFAULT_COUNT: int = 10

    # Optional Google Gemini AI API Key for live AI question generation
    GEMINI_API_KEY: str | None = None
    GOOGLE_API_KEY: str | None = None

    model_config = {
        "env_file": _find_env_file(),
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }

    @property
    def cors_origin_list(self) -> list[str]:
        if self.CORS_ORIGINS.strip() == "*":
            return ["*"]
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
