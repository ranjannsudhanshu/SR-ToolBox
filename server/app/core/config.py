from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SR ToolBox"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    FRONTEND_URL: str = "http://localhost:5173"
    EXTRA_CORS_ORIGINS: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        origins = [self.FRONTEND_URL, "http://localhost:5173", "http://127.0.0.1:5173"]
        origins.extend(
            origin.strip()
            for origin in self.EXTRA_CORS_ORIGINS.split(",")
            if origin.strip()
        )
        return list(dict.fromkeys(origins))


settings = Settings()
