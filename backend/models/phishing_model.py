import re
import math


class PhishingModel:
    def __init__(self):
        # This is a placeholder model design.
        # In production, load a fitted TF-IDF + LogisticRegression pipeline.
        self.keywords = ["password", "verify", "account", "login", "urgent", "click"]

    def predict_proba(self, text: str) -> float:
        if not text:
            return 0.0
        score = 0
        normalized = text.lower()
        for keyword in self.keywords:
            if re.search(rf"\b{keyword}\b", normalized):
                score += 1
        return min(1.0, score / max(1, len(self.keywords)))
