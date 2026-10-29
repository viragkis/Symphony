from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config =SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+psycopg://cyclesync:cyclesync_dev@db:5432/cyclesync"
    secret_key : str = "csak-fejlesztesre-csereld-le"
    session_max_age_sec : int = 60 * 60 * 24 * 7 #mp-ben - 7nap


settings = Settings()