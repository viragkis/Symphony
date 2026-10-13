from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://cyclesync:cyclesync_dev@db:5432/cyclesync"


settings = Settings()