
import pytest

from fastapi.testclient import TestClient

from app import main


# Dedicated test API key
# This is not the real application secret.
TEST_API_KEY = "local-automated-test-key"

VALID_HEADERS = {
    "X-API-Key": TEST_API_KEY
}

VALID_REQUEST = {
    "error_message": (
        "Database connection timed out during extraction."
    )
}

VALID_CATEGORIES = {
    "Connection Error",
    "Data Quality Error",
    "Schema Error",
    "Permission Error"
}


@pytest.fixture(scope="module")
def client():

    # Temporarily replace the real API key
    # with a dedicated testing key.
    with pytest.MonkeyPatch.context() as monkeypatch:

        monkeypatch.setattr(
            main,
            "API_KEY",
            TEST_API_KEY
        )

        # Start the application and load the approved model
        with TestClient(main.app) as test_client:

            yield test_client


# Test 1: Root endpoint
def test_root_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "running"
    assert data["service"] == "ETL Incident AI Service"


# Test 2: Health endpoint
def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["model_loaded"] is True


# Test 3: Missing API key
def test_missing_api_key(client):

    response = client.post(
        "/predict",
        json=VALID_REQUEST
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid or missing API key."
    )


# Test 4: Incorrect API key
def test_invalid_api_key(client):

    response = client.post(
        "/predict",
        json=VALID_REQUEST,
        headers={
            "X-API-Key": "incorrect-test-key"
        }
    )

    assert response.status_code == 401


# Test 5: Authenticated prediction
def test_authenticated_prediction(client):

    response = client.post(
        "/predict",
        json=VALID_REQUEST,
        headers=VALID_HEADERS
    )

    assert response.status_code == 200


# Test 6: Empty input
def test_empty_error_message(client):

    response = client.post(
        "/predict",
        json={"error_message": ""},
        headers=VALID_HEADERS
    )

    assert response.status_code == 422


# Test 7: Whitespace-only input
def test_whitespace_error_message(client):

    response = client.post(
        "/predict",
        json={"error_message": "       "},
        headers=VALID_HEADERS
    )

    assert response.status_code == 422


# Test 8: Excessively long input
def test_long_error_message(client):

    response = client.post(
        "/predict",
        json={"error_message": "A" * 2001},
        headers=VALID_HEADERS
    )

    assert response.status_code == 422


# Test 9: Prediction response validation
def test_prediction_response(client):

    response = client.post(
        "/predict",
        json=VALID_REQUEST,
        headers=VALID_HEADERS
    )

    assert response.status_code == 200

    data = response.json()

    assert "predicted_category" in data
    assert "confidence" in data
    assert "model_version" in data

    assert data["predicted_category"] in VALID_CATEGORIES

    assert 0.0 <= data["confidence"] <= 1.0


# Test 10: Model version verification
def test_approved_model_version(client):

    response = client.post(
        "/predict",
        json=VALID_REQUEST,
        headers=VALID_HEADERS
    )

    assert response.status_code == 200

    data = response.json()

    assert data["model_version"] == main.MODEL_VERSION

    health_response = client.get("/health")

    assert health_response.status_code == 200

    assert health_response.json()["model_version"] == (
        data["model_version"]
    )
