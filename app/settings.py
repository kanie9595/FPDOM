from pydantic import BaseSettings

class Settings(BaseSettings):
    secret_key: str = "dev-secret"
    db_url: str = "sqlite:///data/app.db"

settings = Settings()
