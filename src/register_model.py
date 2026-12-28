
from pathlib import Path
from datetime import datetime, timezone
import json
import shutil
import hashlib
import math
import sys

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

CANDIDATE_DIR = PROJECT_ROOT / "models" / "cloud_candidate"
REGISTRY_DIR = PROJECT_ROOT / "registry"

CONFIG_PATH = (
    PROJECT_ROOT / "config" / "evaluation_config.json"
)

MODEL_NAME = "etl-incident-classifier"
MODEL_VERSION = "v1.0.0"


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def register_model():

    model_path = CANDIDATE_DIR / "candidate_model.joblib"
    metrics_path = CANDIDATE_DIR / "metrics.json"
    gate_path = CANDIDATE_DIR / "gate_result.json"

    # Check required files
    for path in [model_path, metrics_path, gate_path]:
        if not path.is_file():
            raise FileNotFoundError(
                f"Required file not found: {path}"
            )

    metrics = load_json(metrics_path)
    gate = load_json(gate_path)
    config = load_json(CONFIG_PATH)

    # Check evaluation gate
    if gate.get("gate_passed") is not True:
        raise ValueError(
            "Registration blocked: evaluation gate failed."
        )

    # Independently verify evaluation metrics
    accuracy = float(metrics["accuracy"])
    f1_score = float(metrics["f1_score"])

    for value in [accuracy, f1_score]:
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("Invalid evaluation metric.")

    if (
        accuracy < config["min_accuracy"]
        or f1_score < config["min_f1_score"]
    ):
        raise ValueError(
            "Registration blocked: thresholds not satisfied."
        )

    if (
        accuracy != gate["accuracy"]
        or f1_score != gate["f1_score"]
    ):
        raise ValueError(
            "Registration blocked: inconsistent metrics."
        )

    # Create version-specific registry folder
    version_dir = REGISTRY_DIR / MODEL_VERSION

    if version_dir.exists():
        raise ValueError(
            f"Model version {MODEL_VERSION} already exists."
        )

    version_dir.mkdir(parents=True)

    registered_model = version_dir / "model.joblib"

    # Copy model and evaluation evidence
    shutil.copy2(model_path, registered_model)
    shutil.copy2(metrics_path, version_dir / "metrics.json")
    shutil.copy2(gate_path, version_dir / "gate_result.json")

    # Create model metadata
    metadata = {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "model_source": "GitHub Actions",
        "registered_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "model_file": "model.joblib",
        "model_checksum_sha256": calculate_checksum(
            registered_model
        ),
        "accuracy": accuracy,
        "f1_score": f1_score,
        "evaluation_gate": "PASSED",
        "registration_status": "REGISTERED",
        "approval_status": "PENDING",
        "deployment_eligible": False,
        "approved_by": None,
        "approved_at": None
    }

    metadata_path = version_dir / "metadata.json"

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("\nMODEL REGISTRATION")
    print("=" * 45)
    print(f"Model name: {MODEL_NAME}")
    print(f"Model version: {MODEL_VERSION}")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"F1-score: {f1_score:.2%}")
    print("Evaluation gate: PASSED")
    print("Registration status: REGISTERED")
    print("Approval status: PENDING")
    print("Deployment eligible: NO")
    print(f"\nModel saved to: {version_dir}")
    print("=" * 45)
    print("Model registration completed successfully.")


if __name__ == "__main__":
    try:
        register_model()
    except Exception as error:
        print(f"Model registration failed: {error}")
        sys.exit(1)
