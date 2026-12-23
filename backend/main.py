from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.settings import settings
from .routes import image, text
from .services.deepfake_service import DeepfakeService
from .services.phishing_service import PhishingService
from .utils.logger import prediction_logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Loaded once, before the first request. The first ever start downloads about 2 GB of weights.
    prediction_logger.info("AI Security Platform backend starting up")
    app.state.deepfake_service = DeepfakeService()
    app.state.phishing_service = PhishingService()
    prediction_logger.info("Models loaded")
    yield
    prediction_logger.info("AI Security Platform backend shutting down")


app = FastAPI(
    title="AI Security Platform API",
    description="AI-generated image and phishing text detection service",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(image.router)
app.include_router(text.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": settings.app_name}


@app.get("/")
def root():
    return {"message": "API is working"}
