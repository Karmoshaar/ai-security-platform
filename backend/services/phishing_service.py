from ..models.phishing_model import PhishingModel
from ..schemas.text_schema import TextPredictionResponse
from .url_analyzer import analyze_urls

FRAUD_THRESHOLD = 0.5
# A link this risky marks the message as phishing even when the wording looks harmless.
URL_OVERRIDE_RISK = 70


class PhishingService:
    def __init__(self):
        self.model = PhishingModel()

    def predict(self, text: str) -> TextPredictionResponse:
        probabilities = self.model.predict_proba(text)
        urls = analyze_urls(text)
        worst_url = max((url["risk_score"] for url in urls), default=0)

        if probabilities["fraud"] >= FRAUD_THRESHOLD:
            result, confidence = "Phishing", probabilities["fraud"] * 100
        elif worst_url >= URL_OVERRIDE_RISK:
            result, confidence = "Phishing", worst_url
        elif probabilities["spam"] > probabilities["legitimate"]:
            result, confidence = "Spam", probabilities["spam"] * 100
        else:
            result, confidence = "Legitimate", probabilities["legitimate"] * 100

        return TextPredictionResponse(
            result=result,
            confidence=round(confidence, 1),
            is_phishing=result == "Phishing",
            urls_analysis=urls,
        )
