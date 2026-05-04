from ..models.phishing_model import PhishingModel
from ..schemas.text_schema import TextPredictionResponse


class PhishingService:
    def __init__(self):
        self.model = PhishingModel()

    def predict(self, text: str) -> TextPredictionResponse:
        probability = self.model.predict_proba(text)
        label = "Phishing" if probability >= 0.5 else "Legitimate"
        return TextPredictionResponse(result=label, confidence=round(probability, 4))
