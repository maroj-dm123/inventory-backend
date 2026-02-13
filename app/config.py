from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_name: str = "Inventory Management System"
    environment: str = Field(default="development")

    # Database
    database_url: str = Field(
        default="postgresql+psycopg2://inventory_user:inventory_password@db:5432/inventory_db",
        description="SQLAlchemy-compatible database URL",
    )

    # ML
    ml_model_dir: str = Field(default="ml_models")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


