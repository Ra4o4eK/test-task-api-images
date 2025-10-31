from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_PASSWORD: str
    DB_NAME: str
    DB_USER: str
    DB_HOST: str
    DB_PORT: int

    API_TOKEN: str = "testtoken"
    LOG_DIR: str = "logs"
    LOG_LEVEL: str = "INFO"

    HOST: str = '0.0.0.0'
    PORT: int = 8080

    @property
    def db_path(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()