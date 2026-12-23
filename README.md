# AI Security Platform

A FastAPI backend and a React frontend (`frontend/`) with two detectors:

- **AI-generated images** — is this picture made by an AI generator? Includes a heatmap of the areas that drove the verdict.
- **Phishing messages** — Arabic, English and other languages, plus a rule-based check of every link in the message.

## Run

**1. Backend** — Python 3.12, from the root of this repository:

```bash
python3.12 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.main:app
```

The first start downloads about 2 GB of model weights, so do it **before** a demo. They are cached
afterwards; set `HF_HUB_OFFLINE=1` to run without internet.

**2. Frontend** — Node.js, in a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Then open <http://localhost:5173>.

Check a running backend with `pip install requests` and `python test_api.py`. API docs: <http://127.0.0.1:8000/docs>

If port 8000 is taken, start the backend with `--port 8010` and put `VITE_API_URL=http://127.0.0.1:8010` in `frontend/.env.local`.

## API

| Endpoint | Input | Output |
|---|---|---|
| `POST /predict-image` | image file, up to 15 MB | `label`, `is_fake`, `fake_probability`, `real_probability` (0–100), `heatmap` (base64 JPEG) |
| `POST /predict-text` | `{"text": "..."}` | `result` (Phishing / Spam / Legitimate), `confidence` (0–100), `is_phishing`, `urls_analysis` |
| `GET /health` | – | service status |

## How it works

**Images.** Two pre-trained detectors score the picture:
[CommunityForensics ViT](https://huggingface.co/buildborderless/CommunityForensics-DeepfakeDet-ViT) (MIT) and
[a SwinV2 detector](https://huggingface.co/haywoodsloan/ai-image-detector-deploy) (Apache-2.0).
We did not train these networks. We compared five public models on our own test images and fitted a small
logistic regression that combines the chosen pair (`backend/models/image_fusion.json`).

**Text.** [phishing-scam-detector-base](https://huggingface.co/Horizon-Labs/phishing-scam-detector-base)
(Apache-2.0, multilingual) classifies the message. `backend/services/url_analyzer.py` then checks each link with
readable rules: brand imitation, look-alike letters, risky domains, shorteners. It never opens the link.

## Limits

- **Face swaps are not detected.** None of the five models we compared could tell a swapped face from a real photo.
- Images from new generators can be missed. Real photos are sometimes flagged, and polished stock pictures
  (objects cut out on a white background, graphics) are flagged often. See `evaluation/RESULTS.md`.
- The heatmap is an approximate, noisy hint about the model's attention. It does not mark "the fake part".
- Genuine automated messages (bank alerts, parcel tracking) can be flagged as phishing.
- A result is an estimate, not proof.

## Evaluation

```bash
pip install scikit-learn
python -m evaluation.evaluate images --data path/to/data
python -m evaluation.evaluate texts --data path/to/data
```

`fit` uses one half of the images and `images` measures the other half, which was never used for choosing or fitting anything.

## Structure

```
backend/
├── main.py        # app, loads the models once at startup
├── core/          # settings
├── routes/        # HTTP endpoints
├── services/      # verdict logic, link analysis
├── models/        # model loading and inference
├── schemas/       # request / response contracts
└── utils/         # logging (verdicts only, never message text or file names)
evaluation/        # measurement script and our Arabic test messages
frontend/          # React + Vite user interface
```

## Origin

Based on [AI-Security-Platform](https://github.com/AbdulmjeedBare/AI-Security-Platform) and
[ai-frontend](https://github.com/AbdulmjeedBare/ai-frontend) by AbdulmjeedBare.
