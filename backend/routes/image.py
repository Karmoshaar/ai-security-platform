import io

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError

from ..core.settings import settings
from ..schemas.image_schema import ImagePredictionResponse
from ..utils.logger import prediction_logger

router = APIRouter()


def _read_image(data: bytes) -> Image.Image:
    if len(data) > settings.max_image_bytes:
        raise HTTPException(status_code=413, detail="حجم الصورة أكبر من المسموح (15 ميغابايت).")
    try:
        # Apply the camera rotation so the heatmap matches what the browser shows.
        return ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="الملف ليس صورة صالحة.")


# A plain `def`: FastAPI runs it in a worker thread, so inference does not block the server.
@router.post("/predict-image", response_model=ImagePredictionResponse, tags=["Image"])
def predict_image(request: Request, file: UploadFile = File(...)):
    image = _read_image(file.file.read(settings.max_image_bytes + 1))
    prediction = request.app.state.deepfake_service.predict(image)
    prediction_logger.info("Image prediction: %s (%.2f%% fake)", prediction.label, prediction.fake_probability)
    return prediction
