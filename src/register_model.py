
from pathlib import Path
from datetime import datetime, timezone
import argparse
import json
import shutil
import hashlib
import math
import sys
import re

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


def register_model(
    candidate_dir=CANDIDATE_DIR,
    model_version=MODEL_VERSION,
    model_source="GitHub Actions"
):

    # Validate model version format
    if not re.fullmatch(
        r"v\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?",
        model_version
    ):
        raise ValueError("Invalid model version format.")

    # Candidate file paths
    model_path = candidate_dir / "candidate_model.joblib"
    metrics_path = candidate_dir / "metrics.json"
    gate_path = candidate_dir / "gate_result.json"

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

    # Check minimum performance thresholds
    if (
        accuracy < config["min_accuracy"]
        or f1_score < config["min_f1_score"]
    ):
        raise ValueError(
            "Registration blocked: thresholds not satisfied."
        )

    # Check consistency of evaluation results
    if (
        accuracy != gate["accuracy"]
        or f1_score != gate["f1_score"]
    ):
        raise ValueError(
            "Registration blocked: inconsistent metrics."
        )

    # Create version-specific registry folder
    version_dir = REGISTRY_DIR / model_version

    # Prevent overwriting an existing model version
    if version_dir.exists():
        raise ValueError(
            f"Model version {model_version} already exists."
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
        "model_version": model_version,
        "model_source": model_source,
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

    # Display registration results
    print("\nMODEL REGISTRATION")
    print("=" * 45)
    print(f"Model name: {MODEL_NAME}")
    print(f"Model version: {model_version}")
    print(f"Model source: {model_source}")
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

    parser = argparse.ArgumentParser(
        description="Register an evaluated ML model."
    )

    parser.add_argument(
        "--candidate-dir",
        type=Path,
        default=CANDIDATE_DIR
    )

    parser.add_argument(
        "--version",
        default=MODEL_VERSION
    )

    parser.add_argument(
        "--source",
        default="GitHub Actions"
    )

    args = parser.parse_args()

    try:
        register_model(
            candidate_dir=args.candidate_dir,
            model_version=args.version,
            model_source=args.source
        )

    except Exception as error:
        print(f"Model registration failed: {error}")
        sys.exit(1)
