
from pathlib import Path
import hashlib
import json
import re
import joblib

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_DIR = PROJECT_ROOT / "registry"


class ModelService:

    def __init__(self, model_version):

        self.model_version = model_version
        self.model = None

    @staticmethod
    def load_json(path):

        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def calculate_checksum(path):

        return hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

    def load_model(self):

        # Validate model version
        if not re.fullmatch(
            r"v\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?",
            self.model_version
        ):
            raise ValueError("Invalid model version.")

        version_dir = (
            REGISTRY_DIR / self.model_version
        )

        model_path = version_dir / "model.joblib"
        metadata_path = version_dir / "metadata.json"
        gate_path = version_dir / "gate_result.json"

        approval_path = (
            REGISTRY_DIR
            / "approvals"
            / f"{self.model_version}.json"
        )

        # Verify required files
        for path in [
            model_path,
            metadata_path,
            gate_path,
            approval_path
        ]:
            if not path.is_file():
                raise FileNotFoundError(
                    f"Required file not found: {path}"
                )

        metadata = self.load_json(metadata_path)
        approval = self.load_json(approval_path)
        gate = self.load_json(gate_path)

        # Verify model version
        if (
            metadata["model_version"] != self.model_version
            or approval["model_version"] != self.model_version
        ):
            raise ValueError("Model version mismatch.")

        # Verify registration
        if metadata["registration_status"] != "REGISTERED":
            raise ValueError("Model is not registered.")

        # Verify evaluation gate
        if gate.get("gate_passed") is not True:
            raise ValueError("Model evaluation gate failed.")

        if (
            metadata["evaluation_gate"] != "PASSED"
            or approval["evaluation_gate"] != "PASSED"
        ):
            raise ValueError("Invalid evaluation status.")

        # Verify manual approval
        if approval["approval_status"] != "APPROVED":
            raise ValueError("Model is not approved.")

        if approval.get("deployment_eligible") is not True:
            raise ValueError(
                "Model is not eligible for deployment."
            )

        # Verify model integrity
        actual_checksum = self.calculate_checksum(
            model_path
        )

        if (
            actual_checksum
            != metadata["model_checksum_sha256"]
        ):
            raise ValueError(
                "Registered model checksum mismatch."
            )

        if (
            actual_checksum
            != approval["model_checksum_sha256"]
        ):
            raise ValueError(
                "Approved model checksum mismatch."
            )

        # Load the trusted, verified model
        self.model = joblib.load(model_path)

        print("\nMODEL LOADING SUCCESSFUL")
        print("=" * 45)
        print(f"Model version: {self.model_version}")
        print("Registration status: REGISTERED")
        print("Evaluation gate: PASSED")
        print("Approval status: APPROVED")
        print("Checksum verification: PASSED")
        print("Model loaded: YES")
        print("=" * 45)

    def predict(self, error_message):

        if self.model is None:
            raise RuntimeError("Model is not loaded.")

        prediction = self.model.predict(
            [error_message]
        )[0]

        probabilities = self.model.predict_proba(
            [error_message]
        )[0]

        confidence = float(max(probabilities))

        return {
            "predicted_category": str(prediction),
            "confidence": round(confidence, 4),
            "model_version": self.model_version
        }
