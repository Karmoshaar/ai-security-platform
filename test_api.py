"""Quick check of a running backend: python test_api.py [http://127.0.0.1:8000]"""
import io
import sys

import requests
from PIL import Image

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"


def predict_text(text: str) -> dict:
    response = requests.post(f"{BASE}/predict-text", json={"text": text}, timeout=120)
    response.raise_for_status()
    return response.json()


phishing = predict_text("تم إيقاف حسابك البنكي، اضغط الرابط وأدخل كلمة المرور فوراً http://paypal-verify.xyz/login")
assert phishing["is_phishing"] is True, phishing
assert phishing["urls_analysis"][0]["is_suspicious"] is True, phishing

normal = predict_text("مرحبا، بنلتقي بكرا الساعة خمسة بالمقهى؟")
assert normal["is_phishing"] is False, normal

buffer = io.BytesIO()
Image.new("RGB", (400, 300), (40, 90, 200)).save(buffer, "PNG")
response = requests.post(f"{BASE}/predict-image", files={"file": ("test.png", buffer.getvalue())}, timeout=120)
response.raise_for_status()
image = response.json()
assert set(image) == {"label", "is_fake", "fake_probability", "real_probability", "heatmap"}, set(image)
assert abs(image["fake_probability"] + image["real_probability"] - 100) < 0.1, image

broken = requests.post(f"{BASE}/predict-image", files={"file": ("test.jpg", b"not an image")}, timeout=30)
assert broken.status_code == 400, broken.status_code

print("All API checks passed.")
