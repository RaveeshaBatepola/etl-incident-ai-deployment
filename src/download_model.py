

import ssl
import truststore

from pathlib import Path
from urllib.request import Request, urlopen
from tempfile import TemporaryDirectory

import hashlib
import json
import os
import re
import shutil
import zipfile


PROJECT_ROOT = Path(__file__).resolve().parents[1]

REGISTRY_DIR = PROJECT_ROOT / "registry"

GITHUB_REPOSITORY = (
    "RaveeshaBatepola/etl-incident-ai-deployment"
)

MODEL_VERSION = os.getenv(
    "MODEL_VERSION",
    "v1.0.0"
)


def load_json(path):

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_checksum(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def download_model():

    # Validate version format
    if not re.fullmatch(
        r"v\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?",
        MODEL_VERSION
    ):
        raise ValueError("Invalid model version.")

    version_dir = REGISTRY_DIR / MODEL_VERSION

    approval_path = (
        REGISTRY_DIR
        / "approvals"
        / f"{MODEL_VERSION}.json"
    )

    # Verify approval before downloading
    if not approval_path.is_file():
        raise FileNotFoundError(
            "Model approval record not found."
        )

    approval = load_json(approval_path)

    if approval["model_version"] != MODEL_VERSION:
        raise ValueError("Approval version mismatch.")

    if approval["approval_status"] != "APPROVED":
        raise ValueError("Model is not approved.")

    if approval.get("deployment_eligible") is not True:
        raise ValueError(
            "Model is not eligible for deployment."
        )

    if approval["evaluation_gate"] != "PASSED":
        raise ValueError("Model evaluation gate failed.")

    # Construct GitHub release URL
    asset_name = (
        f"etl-incident-classifier-{MODEL_VERSION}.zip"
    )

    download_url = (
        f"https://github.com/{GITHUB_REPOSITORY}"
        f"/releases/download/{MODEL_VERSION}"
        f"/{asset_name}"
    )

    print("\nMODEL DOWNLOAD")
    print("=" * 45)
    print(f"Model version: {MODEL_VERSION}")
    print("Approval status: APPROVED")
    print("Deployment eligible: YES")
    print(f"Download URL: {download_url}")

    required_files = [
        "model.joblib",
        "metadata.json",
        "metrics.json",
        "gate_result.json"
    ]

    # Download and validate in a temporary directory
    with TemporaryDirectory() as temp_dir:

        temp_path = Path(temp_dir)
        zip_path = temp_path / asset_name

        request = Request(
            download_url,
            headers={
                "User-Agent": "ETL-Incident-AI-Service"
            }
        )

        # Use operating system certificate verification
        ssl_context = truststore.SSLContext(
            ssl.PROTOCOL_TLS_CLIENT
        )

        # Download model package securely
        with urlopen(
            request,
            timeout=60,
            context=ssl_context
        ) as response:

            with open(zip_path, "wb") as file:
                shutil.copyfileobj(response, file)

        print("Model package downloaded successfully.")

        # Extract only the expected files
        with zipfile.ZipFile(zip_path, "r") as archive:

            for filename in required_files:

                if filename not in archive.namelist():
                    raise FileNotFoundError(
                        f"Missing package file: {filename}"
                    )

                with archive.open(filename) as source:

                    with open(
                        temp_path / filename,
                        "wb"
                    ) as destination:

                        shutil.copyfileobj(
                            source,
                            destination
                        )

        metadata = load_json(
            temp_path / "metadata.json"
        )

        gate = load_json(
            temp_path / "gate_result.json"
        )

        if metadata["model_version"] != MODEL_VERSION:
            raise ValueError("Model version mismatch.")

        if metadata["registration_status"] != "REGISTERED":
            raise ValueError("Model is not registered.")

        if gate.get("gate_passed") is not True:
            raise ValueError("Evaluation gate failed.")

        actual_checksum = calculate_checksum(
            temp_path / "model.joblib"
        )

        # Verify registered and approved checksums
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

        # Save only after successful verification
        version_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        for filename in required_files:

            shutil.copy2(
                temp_path / filename,
                version_dir / filename
            )

    print("Registration status: REGISTERED")
    print("Evaluation gate: PASSED")
    print("Checksum verification: PASSED")
    print(f"Model saved to: {version_dir}")
    print("=" * 45)
    print("MODEL DOWNLOAD COMPLETED SUCCESSFULLY")


if __name__ == "__main__":

    try:
        download_model()

    except Exception as error:

        print(f"Model download failed: {error}")

        raise SystemExit(1)
