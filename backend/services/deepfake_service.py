import base64

import cv2
from PIL import Image

from ..models.deepfake_model import DeepfakeModel
from ..schemas.image_schema import ImagePredictionResponse


class DeepfakeService:
    def __init__(self):
        self.model = DeepfakeModel()

    def predict(self, image: Image.Image) -> ImagePredictionResponse:
        probability, overlay = self.model.analyze(image)
        is_fake = probability >= 0.5
        _, buffer = cv2.imencode(".jpg", cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))
        return ImagePredictionResponse(
            label="Fake" if is_fake else "Real",
            is_fake=is_fake,
            fake_probability=round(probability * 100, 2),
            real_probability=round((1 - probability) * 100, 2),
            heatmap=base64.b64encode(buffer).decode(),
        )
