from fastapi import APIRouter, UploadFile, File
from ..services.deepfake_service import predict_image
from PIL import Image
import io

router = APIRouter()

@router.post("/predict-image")
async def predict(file: UploadFile = File(...)):
    try:
        # قراءة الصورة
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")

        # استدعاء الخدمة (AI + Heatmap جاهز)
        prob, heatmap = predict_image(image)

        # إرجاع النتيجة
        return {
            "result": "Fake" if prob > 0.5 else "Real",
            "confidence": prob,
            "heatmap": heatmap
        }

    except Exception as e:
        return {
            "error": str(e)
        }