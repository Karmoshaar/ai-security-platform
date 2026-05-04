from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "AI Security Platform"
    allowed_origins: list[str] = ["*"]
    log_file: str = "backend/logs/predictions.log"
    deepfake_model_path: str = "backend/models/deepfake_model.bin"
    phishing_model_path: str = "backend/models/phishing_model.bin"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
