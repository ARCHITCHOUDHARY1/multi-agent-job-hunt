"""Configuration management for the Job Hunt System."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Free LLM API Keys (all FREE!)
    groq_api_key: str = ""
    together_api_key: str = ""
    huggingface_api_key: str = ""
    
    # SerpAPI for job data
    serpapi_key: str = ""
    
    # LangSmith
    langchain_tracing_v2: bool = True
    langchain_api_key: str = ""
    langchain_project: str = "job-hunt-system"
    
    # Database
    chroma_persist_directory: str = "./chroma_db"
    database_url: str = "sqlite+aiosqlite:///./data/jobhunt.db"  # PostgreSQL: postgresql+asyncpg://user:pass@host/db
    
    # Redis & Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    secret_key: str = "dev-secret-key-change-in-production"
    
    # CORS - Allowed origins (comma-separated string)
    cors_origins: str = "http://localhost:3000,http://localhost:7860,http://localhost:8000"
    
    # JWT Authentication
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Gradio
    gradio_server_name: str = "0.0.0.0"
    gradio_server_port: int = 7860
    
    # Project paths
    # backend/config/settings.py -> backend/config -> backend -> root
    project_root: Path = Path(__file__).parent.parent.parent
    data_dir: Path = project_root / "data"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create necessary directories
        self.data_dir.mkdir(exist_ok=True)
        Path(self.chroma_persist_directory).mkdir(exist_ok=True)


# Global settings instance
settings = Settings()
