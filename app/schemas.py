

from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    ConfigDict
)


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


# Foundation model output validation
class FoundationModelOutput(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True
    )

    incident_summary: str = Field(
        ...,
        min_length=10,
        max_length=500
    )

    recommended_actions: list[str] = Field(
        ...,
        min_length=1,
        max_length=5
    )

    @field_validator("recommended_actions")
    @classmethod
    def validate_actions(cls, actions):

        cleaned_actions = []

        for action in actions:

            action = action.strip()

            if not 5 <= len(action) <= 250:
                raise ValueError(
                    "Invalid recommended action length."
                )

            cleaned_actions.append(action)

        return cleaned_actions


# Combined ML and foundation model response
class AnalysisResponse(PredictionResponse):

    incident_summary: str

    recommended_actions: list[str]

    pii_detected: bool

    pii_types: list[str]

    foundation_model_status: Literal[
        "SUCCESS",
        "INPUT_BLOCKED",
        "INVALID_OUTPUT",
        "UNSAFE_OUTPUT",
        "DEPENDENCY_UNAVAILABLE"
    ]

    foundation_model: str

    fallback_used: bool
