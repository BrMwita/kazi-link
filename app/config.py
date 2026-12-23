from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "KaziLink"
    database_url: str = "sqlite:///./kazilink.db"
    debug: bool = True

    # Admin contact
    admin_whatsapp: str = "254706362780"
    admin_email: str = "mwitasharif10@gmail.com"

    # Notifications when a client submits a request
    alert_webhook_url: str | None = None


settings = Settings()