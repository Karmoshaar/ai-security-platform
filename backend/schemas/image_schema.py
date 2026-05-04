from pydantic import BaseModel


class ImagePredictionResponse(BaseModel):
    result: str
    confidence: float
