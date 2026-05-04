from fastapi import APIRouter, HTTPException
from ..schemas.text_schema import TextPredictionRequest, TextPredictionResponse
from ..services.phishing_service import PhishingService
from ..utils.logger import prediction_logger

router = APIRouter()
service = PhishingService()

@router.post("/predict-text", response_model=TextPredictionResponse, tags=["Text"])
async def predict_text(payload: TextPredictionRequest):
    prediction = service.predict(payload.text)

    prediction_logger.info("Text prediction", extra={
        "result": prediction.result,
        "confidence": prediction.confidence,
        "text_length": len(payload.text),
    })

    return prediction
