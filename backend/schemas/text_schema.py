from pydantic import BaseModel, Field


class TextPredictionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)


class UrlAnalysis(BaseModel):
    url: str
    risk_score: float  # 0-100
    is_suspicious: bool
    reasons: list[str]


class TextPredictionResponse(BaseModel):
    result: str  # Phishing | Spam | Legitimate
    confidence: float  # 0-100, confidence in `result`
    is_phishing: bool
    urls_analysis: list[UrlAnalysis]
