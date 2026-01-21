"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""

    # App Info
    app_name: str = "AEO App"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"

    # LLM API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None

    # Database
    database_url: str = "sqlite:///./aeo_app.db"

    # ChromaDB
    chroma_persist_directory: str = "./chroma_db"

    # Crawler Settings
    max_concurrent_requests: int = 5
    request_timeout: int = 30
    user_agent: str = "AEO-Bot/1.0"

    # AI Simulation
    default_llm_model: str = "gpt-4-turbo-preview"
    simulation_prompts_per_scan: int = 20

    # Monitoring
    enable_metrics: bool = True
    metrics_port: int = 9090

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
