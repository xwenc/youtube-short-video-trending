from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    youtube_api_key: str = ""
    database_url: str = "mysql+pymysql://root:123456@127.0.0.1:3306/yt_gaming_radar?charset=utf8mb4"
    default_region: str = "US"
    cors_origins: str = "http://localhost:5173"

    class Config:
        env_file = ".env"


settings = Settings()
