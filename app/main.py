
import os
import secrets

from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Security,
    status
)

from fastapi.security import APIKeyHeader

from app.schemas import (
    PredictionRequest,
    PredictionResponse,
    HealthResponse
)

from app.model_service import ModelService


# Load environment variables
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("API_KEY")

MODEL_VERSION = os.getenv(
    "MODEL_VERSION",
    "v1.0.0"
)

# Initialize model service
model_service = ModelService(MODEL_VERSION)

# Define API key header
api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


# API authentication
def verify_api_key(
    supplied_key: str | None = Security(api_key_header)
):

    if (
        not supplied_key
        or not API_KEY
        or not secrets.compare_digest(
            supplied_key.encode("utf-8"),
            API_KEY.encode("utf-8")
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key."
        )

    return True


# Application startup
@asynccontextmanager
async def lifespan(app: FastAPI):

    if not API_KEY or API_KEY == "replace_with_your_api_key":
        raise RuntimeError(
            "A valid API_KEY must be configured."
        )

    # Load approved model at startup
    model_service.load_model()

    yield

    # Release model during shutdown
    model_service.model = None


# Initialize FastAPI
app = FastAPI(
    title="ETL Incident AI Service",
    description=(
        "Authenticated ETL failure classification "
        "using an approved machine learning model."
    ),
    version="1.0.0",
    lifespan=lifespan
)


# Root endpoint
@app.get("/")
def root():

    return {
        "service": "ETL Incident AI Service",
        "status": "running"
    }


# Health endpoint
@app.get(
    "/health",
    response_model=HealthResponse
)
def health():

    if model_service.model is None:
        raise HTTPException(
            status_code=503,
            detail="Model unavailable."
        )

    return {
        "status": "healthy",
        "model_version": MODEL_VERSION,
        "model_loaded": True
    }


# Authenticated prediction endpoint
@app.post(
    "/predict",
    response_model=PredictionResponse,
    dependencies=[Depends(verify_api_key)]
)
def predict(request: PredictionRequest):

    try:

        return model_service.predict(
            request.error_message
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Prediction service unavailable."
        )
