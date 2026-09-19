from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App Config
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    DEBUG: bool = False
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    SECRET_KEY: str = "development-secret-key-32-chars-min!!"


    # LLM Settings
    GROQ_API_KEY: str = Field(
        ...,
        description="Groq API key for AutoGen agents",
    )
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    # Embedding Settings
    GEMINI_API_KEY: str = Field(
        ...,
        description="Google Gemini API key for embeddings",
    )
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"

    
    # GitHub Access
    GITHUB_TOKEN: str = Field(..., description="GitHub PAT for clone and PR operations")

    # Storage & Broker
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/prinabox"
    REDIS_URL: str = "redis://localhost:6379/0"

    # Qdrant
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_GRPC_PORT: int = 6334
    QDRANT_COLLECTION: str = "repo_codebase"

# Docker Sandbox Parameters
    DOCKER_SANDBOX_IMAGE: str = "prinabox-sandbox:latest"

    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    SANDBOX_WORKSPACE_ROOT: Path = BASE_DIR / "workspaces"  
    SANDBOX_WORKSPACE_ROOT: Path = Path("./workspaces").resolve()
    SANDBOX_CONTAINER_MEMORY_LIMIT: str = "512m"
    SANDBOX_CONTAINER_CPU_LIMIT: float = 1.0
    SANDBOX_TIMEOUT_SECONDS: int = 120


    

    @field_validator("SANDBOX_WORKSPACE_ROOT", mode="after")
    @classmethod
    def ensure_workspace_dir_exists(cls, v: Path) -> Path:
        v.mkdir(parents=True, exist_ok=True)
        return v


@lru_cache
def get_settings() -> Settings:
    """Returns a cached singleton of verified settings."""
    return Settings()