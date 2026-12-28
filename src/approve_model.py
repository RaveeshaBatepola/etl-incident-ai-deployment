
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import math
import argparse
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_DIR = PROJECT_ROOT / "registry"
APPROVAL_DIR = REGISTRY_DIR / "approvals"
CONFIG_PATH = PROJECT_ROOT / "config" / "evaluation_config.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def approve_model(version, reviewer):

    version_dir = REGISTRY_DIR / version

    metadata_path = version_dir / "metadata.json"
    model_path = version_dir / "model.joblib"
    metrics_path = version_dir / "metrics.json"
    gate_path = version_dir / "gate_result.json"

    # Validate required files
    for path in [
        metadata_path,
        model_path,
        metrics_path,
        gate_path
    ]:
        if not path.is_file():
            raise FileNotFoundError(
                f"Required file not found: {path}"
            )

    metadata = load_json(metadata_path)
    metrics = load_json(metrics_path)
    gate = load_json(gate_path)
    config = load_json(CONFIG_PATH)

    # Validate registration
    if metadata["registration_status"] != "REGISTERED":
        raise ValueError("Model is not registered.")

    if metadata["model_version"] != version:
        raise ValueError("Model version mismatch.")

    # Validate evaluation gate
    if gate.get("gate_passed") is not True:
        raise ValueError("Evaluation gate has not passed.")

    if metadata["evaluation_gate"] != "PASSED":
        raise ValueError("Invalid evaluation gate status.")

    # Validate performance
    accuracy = float(metrics["accuracy"])
    f1_score = float(metrics["f1_score"])

    for value in [accuracy, f1_score]:
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("Invalid evaluation metric.")

    if (
        accuracy < config["min_accuracy"]
        or f1_score < config["min_f1_score"]
    ):
        raise ValueError("Model performance is below threshold.")

    if (
        accuracy != metadata["accuracy"]
        or f1_score != metadata["f1_score"]
        or accuracy != gate["accuracy"]
        or f1_score != gate["f1_score"]
    ):
        raise ValueError("Inconsistent evaluation metrics.")

    # Verify model integrity
    actual_checksum = calculate_checksum(model_path)

    if actual_checksum != metadata["model_checksum_sha256"]:
        raise ValueError("Model checksum verification failed.")

    # Validate reviewer
    if not reviewer.strip():
        raise ValueError("Reviewer name is required.")

    # Prevent duplicate approvals
    approval_path = APPROVAL_DIR / f"{version}.json"

    if approval_path.exists():
        raise ValueError("Model version is already approved.")

    # Display model details for manual review
    print("\nMODEL APPROVAL REVIEW")
    print("=" * 45)
    print(f"Model: {metadata['model_name']}")
    print(f"Version: {version}")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"F1-score: {f1_score:.2%}")
    print("Evaluation gate: PASSED")
    print("Checksum verification: PASSED")
    print(f"Reviewer: {reviewer}")

    # Require explicit manual approval
    confirmation = input(
        "\nType APPROVE to approve this model: "
    ).strip()

    if confirmation != "APPROVE":
        print("Approval cancelled. Model remains pending.")
        return

    # Create separate approval record
    APPROVAL_DIR.mkdir(parents=True, exist_ok=True)

    approval = {
        "model_name": metadata["model_name"],
        "model_version": version,
        "model_checksum_sha256": actual_checksum,
        "accuracy": accuracy,
        "f1_score": f1_score,
        "evaluation_gate": "PASSED",
        "approval_status": "APPROVED",
        "deployment_eligible": True,
        "approved_by": reviewer,
        "approved_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    with open(approval_path, "x", encoding="utf-8") as file:
        json.dump(approval, file, indent=4)

    print("\nMODEL APPROVAL COMPLETED")
    print("=" * 45)
    print(f"Model version: {version}")
    print("Approval status: APPROVED")
    print("Deployment eligible: YES")
    print(f"Approved by: {reviewer}")
    print(f"Approval record: {approval_path}")
    print("=" * 45)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--version",
        required=True
    )

    parser.add_argument(
        "--reviewer",
        required=True
    )

    args = parser.parse_args()

    try:
        approve_model(args.version, args.reviewer)
    except Exception as error:
        print(f"Model approval failed: {error}")
        sys.exit(1)
