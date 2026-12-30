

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
    HealthResponse,
    AnalysisResponse
)

from app.model_service import ModelService
from app.llm_service import LLMService
from app.pii_service import mask_pii
from app.guardrails import is_safe_input


# Load environment variables
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("API_KEY")

MODEL_VERSION = os.getenv(
    "MODEL_VERSION",
    "v1.0.0"
)

# Initialize services
model_service = ModelService(MODEL_VERSION)
llm_service = LLMService()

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

    model_service.load_model()

    yield

    model_service.model = None


# Initialize FastAPI
app = FastAPI(
    title="ETL Incident AI Service",
    description=(
        "Authenticated ETL failure classification "
        "and foundation model incident analysis "
        "with PII protection and safety guardrails."
    ),
    version="1.1.0",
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


# Authenticated incident analysis endpoint
@app.post(
    "/analyze",
    response_model=AnalysisResponse,
    dependencies=[Depends(verify_api_key)]
)
def analyze(request: PredictionRequest):

    original_message = request.error_message

    # Mask sensitive information
    sanitized_message, pii_types = mask_pii(
        original_message
    )

    # Perform custom ML classification
    try:

        prediction = model_service.predict(
            sanitized_message
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Prediction service unavailable."
        )

    category = prediction["predicted_category"]

    # Check original input for prompt injection
    if not is_safe_input(original_message):

        analysis = llm_service.fallback(
            category,
            "INPUT_BLOCKED"
        )

    else:

        # Only sanitized information is sent to Groq
        analysis = llm_service.analyze(
            sanitized_message,
            category
        )

    # Combine custom ML and foundation model results
    return {
        **prediction,
        **analysis,
        "pii_detected": bool(pii_types),
        "pii_types": pii_types
    }
