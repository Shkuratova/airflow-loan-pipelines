from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: str
    DB_NAME: str
    DB_USER: str
    DB_PASS: str
    model_config = SettingsConfigDict(
        env_file= Path(__file__).parent / '.env.settings'
    )

settings = Settings()

def get_db_url():
    return (f'postgresql+psycopg2://{settings.DB_USER}:{settings.DB_PASS}@'
            f'{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}')
