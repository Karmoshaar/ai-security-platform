"""Multilingual (Arabic included) phishing, scam and spam text classifier."""
import threading

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from ..core.settings import settings
from .deepfake_model import pick_device

MAX_TOKENS = 1024


class PhishingModel:
    def __init__(self):
        self.device = pick_device()
        self.tokenizer = AutoTokenizer.from_pretrained(settings.text_model, revision=settings.text_revision)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            settings.text_model, revision=settings.text_revision, use_safetensors=True
        ).to(self.device).eval()
        self._lock = threading.Lock()

    def predict_proba(self, text: str) -> dict[str, float]:
        """Probabilities for `legitimate`, `spam` and `fraud`; they sum to 1."""
        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=MAX_TOKENS).to(self.device)
        with self._lock, torch.no_grad():
            probabilities = self.model(**inputs).logits.float().softmax(-1)[0].cpu().tolist()
        return {self.model.config.id2label[i]: p for i, p in enumerate(probabilities)}
