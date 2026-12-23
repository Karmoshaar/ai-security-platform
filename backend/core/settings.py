from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI Security Platform"
    allowed_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
    log_file: Path = BACKEND_DIR / "logs" / "predictions.log"
    max_image_bytes: int = 15 * 1024 * 1024

    # Pre-trained models from Hugging Face. Revisions are pinned so results stay reproducible.
    image_vit_model: str = "buildborderless/CommunityForensics-DeepfakeDet-ViT"
    image_vit_revision: str = "ac6ee457bea904a373065754107451793b56db00"
    image_swin_model: str = "haywoodsloan/ai-image-detector-deploy"
    image_swin_revision: str = "4ae1822603cb1ec980c217cfde1ef1b8e0477a16"
    text_model: str = "Horizon-Labs/phishing-scam-detector-base"
    text_revision: str = "a2fb6db407da057a977e2c669e31c11184120f0f"


settings = Settings()
