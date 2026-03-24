from pydantic_settings import BaseSettings, SettingsConfigDict, TomlConfigSettingsSource


class Settings(BaseSettings):
    # --- 非機密（config.toml からロード） ---
    port: int = 8080
    host: str = "0.0.0.0"
    session_ttl_days: int = 90
    apns_bundle_id: str = "jp.aiseed.hub"
    sites_dir: str = "/var/www/aiseed-sites"
    sites_base_url: str = "https://sites.aiseed.jp"
    uploads_dir: str = "/var/www/aiseed-sites/uploads"
    uploads_base_url: str = "https://sites.aiseed.jp/uploads"
    cors_allow_origin: str = "*"

    # --- 機密（.env 必須・デフォルトなし） ---
    database_url: str
    session_secret: str
    google_client_id: str
    apple_team_id: str
    apple_key_id: str
    apple_private_key_path: str
    apns_key_path: str
    apns_key_id: str
    apns_team_id: str
    fcm_service_account_path: str
    fcm_project_id: str
    anthropic_api_key: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        toml_file="config.toml",
    )

    @classmethod
    def settings_customise_sources(cls, settings_cls, **kwargs):
        """優先順位: 環境変数 > .env > config.toml > コード内デフォルト"""
        return (
            kwargs["env_settings"],
            kwargs["dotenv_settings"],
            TomlConfigSettingsSource(settings_cls),
            kwargs["init_settings"],
        )


settings = Settings()
