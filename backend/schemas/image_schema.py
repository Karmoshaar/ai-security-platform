from pydantic import BaseModel


class ImagePredictionResponse(BaseModel):
    label: str  # Fake | Real
    is_fake: bool
    fake_probability: float  # 0-100
    real_probability: float  # 0-100
    heatmap: str  # base64 JPEG
