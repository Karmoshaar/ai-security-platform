# AI Security Platform

This project provides a clean, production-style backend architecture for an AI security platform with two detection services:

- **Deepfake Image Detection**
- **Phishing Text Detection**

## Backend Structure

```
project/
│
├── backend/
│   ├── main.py
│   ├── core/
│   ├── routes/
│   │   ├── image.py
│   │   └── text.py
│   ├── services/
│   │   ├── deepfake_service.py
│   │   └── phishing_service.py
│   ├── models/
│   │   ├── deepfake_model.py
│   │   └── phishing_model.py
│   ├── schemas/
│   │   ├── image_schema.py
│   │   └── text_schema.py
│   ├── utils/
│   │   └── logger.py
│   └── logs/
├── frontend/
└── README.md
```

## API Endpoints

- `POST /predict-image` — accepts image upload, returns JSON with `result` and `confidence`
- `POST /predict-text` — accepts text payload, returns phishing prediction with `confidence`

## Notes

- Models are organized in `backend/models`
- Business logic is in `backend/services`
- API contracts are defined in `backend/schemas`
- Logging writes prediction events to `backend/logs/predictions.log`

## Run

```bash
cd backend
uvicorn main:app --reload
```

## Best Practices

- Keep routes thin and delegate logic to services
- Use schemas for request/response validation
- Centralize config in `backend/core/settings.py`
- Store logs separately for audit and monitoring
