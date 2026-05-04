from pydantic import BaseModel


class TextPredictionRequest(BaseModel):
    text: str


class TextPredictionResponse(BaseModel):
    result: str
    confidence: float
