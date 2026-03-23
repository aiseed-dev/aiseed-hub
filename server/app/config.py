from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    port: int = 8080
    host: str = "0.0.0.0"
    database_url: str = "postgresql+asyncpg://aiseed:password@localhost:5432/aiseed_hub"

    google_client_id: str = ""
    apple_team_id: str = ""
    apple_key_id: str = ""
    apple_private_key_path: str = ""

    session_secret: str = "change-me"
    session_ttl_days: int = 90

    fcm_service_account_path: str = ""

    site_token_secret: str = "change-me"

    cors_allow_origin: str = "*"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
