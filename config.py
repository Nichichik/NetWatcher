from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    telegram_token: str
    telegram_chat_id: str
    scan_range: str
    scan_ports: str
    model_config = SettingsConfigDict(env_file='.env')

settings = Settings()