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

    # APNs (iOS push)
    apns_key_path: str = ""
    apns_key_id: str = ""
    apns_team_id: str = ""
    apns_bundle_id: str = "jp.aiseed.hub"

    # FCM (Android push)
    fcm_service_account_path: str = ""
    fcm_project_id: str = ""

    site_token_secret: str = "change-me"

    # Claude API (site builder)
    anthropic_api_key: str = ""

    # Cloudflare (site builder deploy)
    cf_account_id: str = ""
    cf_api_token: str = ""
    cf_pages_project: str = "aiseed-sites"

    # web creator (template source)
    web_creator_base_url: str = "https://creator.aiseed.jp/api/v1"

    cors_allow_origin: str = "*"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
