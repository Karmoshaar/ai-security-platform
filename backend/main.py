from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .routes import image, text
from .core.settings import settings
from .utils.logger import prediction_logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    prediction_logger.info("AI Security Platform backend starting up")
    yield
    prediction_logger.info("AI Security Platform backend shutting down")

app = FastAPI(
    title="AI Security Platform API",
    description="Deepfake image and phishing text detection service",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(image.router)
app.include_router(text.router)

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "AI Security Platform"}


@app.get("/")
def root():
    return {"message": "API is working"}
