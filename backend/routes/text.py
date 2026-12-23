from fastapi import APIRouter, Request

from ..schemas.text_schema import TextPredictionRequest, TextPredictionResponse
from ..utils.logger import prediction_logger

router = APIRouter()


@router.post("/predict-text", response_model=TextPredictionResponse, tags=["Text"])
def predict_text(request: Request, payload: TextPredictionRequest):
    prediction = request.app.state.phishing_service.predict(payload.text)
    prediction_logger.info(
        "Text prediction: %s (%.1f%%), %d characters", prediction.result, prediction.confidence, len(payload.text)
    )
    return prediction
