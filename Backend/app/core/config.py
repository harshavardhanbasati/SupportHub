
from pydantic_settings import BaseSettings, SettingsConfigDict
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    app_name: str = "SupportHub"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"

    database_url: str = os.getenv("DATABASE_URL")
    secret_key: str

    access_token_expire_minutes: int = 30

    frontend_url: str = "http://localhost:5173"
    cors_origins: str = "http://localhost:5173"

    max_upload_size_mb: int = 10
    upload_dir: str = "uploads"

    supabase_url: str | None = None
    supabase_service_role_key: str | None = None
    supabase_storage_bucket: str = "ticket-attachments"

    rate_limit_auth_requests: int = 20
    rate_limit_auth_window_seconds: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    @property
    def allowed_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


settings = Settings()
