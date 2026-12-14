"""Application configuration using Pydantic Settings."""

from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Central configuration loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=[str(_ROOT_ENV), str(_BACKEND_ENV)],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "ResearchMate AI"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Storage & Limits
    MAX_FILE_SIZE_MB: int = 20
    DATA_DIR: str = "./data"

    # Embedding & Chunking
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    CHUNK_SIZE_TOKENS: int = 512
    CHUNK_OVERLAP_TOKENS: int = 64
    DEFAULT_TOP_K: int = 5
    ENABLE_RERANKER: bool = False
    RERANKER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # LLM Provider ("none", "openai_compatible", "gemini", "huggingface")
    LLM_PROVIDER: str = "none"
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"
    HF_API_TOKEN: str = ""
    HF_MODEL: str = "Qwen/Qwen2.5-7B-Instruct"

    # Optional access token for multi-user or exposed deployments
    API_ACCESS_TOKEN: str = ""

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def data_path(self) -> Path:
        # Keep the application storage anchored to backend/ when a relative
        # path is configured.  Starting uvicorn from the repository root must
        # not make existing uploads and indexes disappear.
        configured = Path(self.DATA_DIR)
        if not configured.is_absolute():
            configured = Path(__file__).resolve().parents[2] / configured
        return configured.resolve()

    @property
    def uploads_dir(self) -> Path:
        path = self.data_path / "uploads"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def metadata_dir(self) -> Path:
        path = self.data_path / "metadata"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def indexes_dir(self) -> Path:
        path = self.data_path / "indexes"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def conversations_dir(self) -> Path:
        path = self.data_path / "conversations"
        path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
