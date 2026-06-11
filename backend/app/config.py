from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "mysql+pymysql://root:@localhost:3306/octopic"
    upload_dir: str = "./uploads"
    max_file_size_mb: int = 50
    cors_origins: str = "http://localhost:5173"
    allowed_extensions: str = ".pdf,.docx"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
