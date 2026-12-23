"""AI-generated image detector.

Two pre-trained detectors (a ViT and a SwinV2) each score the image. Their scores are
combined by a small logistic regression that we fitted ourselves with
`evaluation/evaluate.py fit`; its coefficients live in `image_fusion.json`.
"""
import json
import threading
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForImageClassification

from ..core.settings import settings

FUSION_FILE = Path(__file__).with_name("image_fusion.json")
LOGIT_LIMIT = 13.8  # keeps one over-confident model from dominating the other
HEATMAP_MAX_SIDE = 800


def pick_device() -> str:
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


class DeepfakeModel:
    def __init__(self, fusion: dict | None = None):
        self.device = pick_device()
        self.vit, self.vit_processor = self._load(settings.image_vit_model, settings.image_vit_revision)
        self.swin, self.swin_processor = self._load(settings.image_swin_model, settings.image_swin_revision)
        self.fusion = fusion or json.loads(FUSION_FILE.read_text())
        self._lock = threading.Lock()

        self._features: dict[str, torch.Tensor] = {}
        # Only the CLS token reaches the ViT classifier, so patch tokens stop mattering after
        # the last block. We therefore read them at the input of that block.
        self.vit.vit.layers[-1].register_forward_pre_hook(self._keep("vit"))
        self.swin.swinv2.layernorm.register_forward_pre_hook(self._keep("swin"))

    def _load(self, name: str, revision: str):
        processor = AutoImageProcessor.from_pretrained(name, revision=revision)
        model = AutoModelForImageClassification.from_pretrained(name, revision=revision, use_safetensors=True)
        return model.to(self.device).eval(), processor

    def _keep(self, key: str):
        def hook(_module, args):
            if torch.is_grad_enabled():
                self._features[key] = args[0]
        return hook

    def _model_logits(self, images: list[Image.Image]) -> tuple[torch.Tensor, torch.Tensor]:
        """Log-odds that each image is AI-generated, one tensor per model."""
        vit_in = self.vit_processor(images=images, return_tensors="pt").to(self.device)
        swin_in = self.swin_processor(images=images, return_tensors="pt").to(self.device)
        vit = self.vit(**vit_in).logits[:, 0]
        swin = self.swin(**swin_in).logits  # 0 = artificial, 1 = real
        return vit, swin[:, 0] - swin[:, 1]

    def model_scores(self, images: list[Image.Image]) -> np.ndarray:
        with self._lock, torch.no_grad():
            logits = torch.stack(self._model_logits(images), dim=1)
        return logits.clamp(-LOGIT_LIMIT, LOGIT_LIMIT).float().cpu().numpy()

    def fuse(self, scores: np.ndarray) -> np.ndarray:
        weights = np.array([self.fusion["weights"]["vit"], self.fusion["weights"]["swin"]])
        return 1 / (1 + np.exp(-(scores @ weights + self.fusion["bias"])))

    def analyze(self, image: Image.Image) -> tuple[float, np.ndarray]:
        """Return P(AI-generated) and an RGB heatmap overlay explaining the verdict."""
        with self._lock, torch.enable_grad():
            vit, swin = self._model_logits([image])
            scores = torch.stack([vit, swin], dim=1).detach().clamp(-LOGIT_LIMIT, LOGIT_LIMIT)
            probability = float(self.fuse(scores.float().cpu().numpy())[0])

            combined = self.fusion["weights"]["vit"] * vit[0] + self.fusion["weights"]["swin"] * swin[0]
            features = [self._features["vit"], self._features["swin"]]
            gradients = torch.autograd.grad(combined, features)
            # Contribution of every patch to the combined score (gradient x activation).
            vit_map, swin_map = ((g * f).sum(-1)[0].detach().float().cpu().numpy()
                                 for g, f in zip(gradients, features))
            self._features.clear()

        direction = 1 if probability >= 0.5 else -1
        heat = self._to_image_space(vit_map[1:], swin_map, image.size) * direction
        return probability, self._overlay(np.maximum(heat, 0), image)

    def _to_image_space(self, vit_map: np.ndarray, swin_map: np.ndarray, size: tuple[int, int]) -> np.ndarray:
        width, height = size
        swin_side = int(round(len(swin_map) ** 0.5))
        vit_side = int(round(len(vit_map) ** 0.5))
        heat = cv2.resize(swin_map.reshape(swin_side, swin_side), (width, height),
                          interpolation=cv2.INTER_CUBIC) / (width * height / swin_side**2)

        # The ViT only sees a centre crop, so its map is placed back where the crop came from.
        crop = min(width, height) * self.vit_processor.crop_size["height"] / self.vit_processor.size["shortest_edge"]
        crop = max(1, int(crop))
        left, top = (width - crop) // 2, (height - crop) // 2
        heat[top:top + crop, left:left + crop] += cv2.resize(
            vit_map.reshape(vit_side, vit_side), (crop, crop), interpolation=cv2.INTER_CUBIC
        ) / (crop * crop / vit_side**2)
        return heat

    @staticmethod
    def _overlay(heat: np.ndarray, image: Image.Image) -> np.ndarray:
        scale = min(1.0, HEATMAP_MAX_SIDE / max(image.size))
        size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
        heat = cv2.resize(heat.astype(np.float32), size, interpolation=cv2.INTER_AREA)
        heat = cv2.GaussianBlur(heat, (0, 0), max(size) / 60)
        peak = np.percentile(heat, 99.5)
        heat = np.clip(heat / peak, 0, 1) if peak > 0 else np.zeros_like(heat)
        colours = cv2.cvtColor(cv2.applyColorMap(np.uint8(255 * heat), cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)
        return cv2.addWeighted(np.asarray(image.resize(size)), 0.6, colours, 0.4, 0)
