
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class PredictionRequest(BaseModel):

    error_message: str = Field(
        ...,
        min_length=5,
        max_length=2000,
        description="ETL error message to classify"
    )

    @field_validator("error_message", mode="before")
    @classmethod
    def validate_error_message(cls, value):

        if isinstance(value, str):
            value = value.strip()

        return value


class PredictionResponse(BaseModel):

    predicted_category: Literal[
        "Connection Error",
        "Data Quality Error",
        "Schema Error",
        "Permission Error"
    ]

    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0
    )

    model_version: str


class HealthResponse(BaseModel):

    status: str
    model_version: str
    model_loaded: bool
