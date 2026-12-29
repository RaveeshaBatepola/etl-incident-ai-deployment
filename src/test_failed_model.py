
from pathlib import Path
import json
import subprocess
import sys

from evaluation_gate import evaluate_gate

PROJECT_ROOT = Path(__file__).resolve().parents[1]

FAILED_DIR = (
    PROJECT_ROOT / "models" / "failed_candidate"
)

CONFIG_PATH = (
    PROJECT_ROOT / "config" / "evaluation_config.json"
)

REGISTRY_DIR = PROJECT_ROOT / "registry"

TEST_VERSION = "v0.0.1-failed"


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def test_failed_model():

    metrics = load_json(
        FAILED_DIR / "metrics.json"
    )

    config = load_json(CONFIG_PATH)

    version_dir = REGISTRY_DIR / TEST_VERSION

    if version_dir.exists():
        raise RuntimeError(
            "Test version already exists. "
            "Cannot safely run this test."
        )

    # Reuse the existing evaluation gate
    gate_result = evaluate_gate(metrics, config)

    # Save failed evaluation evidence
    with open(
        FAILED_DIR / "gate_result.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(gate_result, file, indent=4)

    print("\nFAILED MODEL EVALUATION")
    print("=" * 45)

    print(
        f"Accuracy: {metrics['accuracy']:.2%}"
    )

    print(
        f"Required accuracy: "
        f"{config['min_accuracy']:.2%}"
    )

    print(
        f"F1-score: {metrics['f1_score']:.2%}"
    )

    print(
        f"Required F1-score: "
        f"{config['min_f1_score']:.2%}"
    )

    print(f"Gate status: {gate_result['status']}")

    if gate_result["gate_passed"] is not False:
        raise RuntimeError(
            "TEST FAILED: Weak model passed the gate."
        )

    print("\nAttempting model registration...")
    print(f"Candidate version: {TEST_VERSION}")

    # Execute the actual registration script
    result = subprocess.run(
        [
            sys.executable,
            str(PROJECT_ROOT / "src" / "register_model.py"),
            "--candidate-dir",
            str(FAILED_DIR),
            "--version",
            TEST_VERSION
        ],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT
    )

    print(result.stdout)

    if result.stderr:
        print(result.stderr)

    # Verify that registration was blocked
    if result.returncode == 0:
        raise RuntimeError(
            "TEST FAILED: Registration unexpectedly succeeded."
        )

    if "evaluation gate failed" not in result.stdout.lower():
        raise RuntimeError(
            "TEST FAILED: Registration failed for "
            "an unexpected reason."
        )

    if version_dir.exists():
        raise RuntimeError(
            "TEST FAILED: Failed model was registered."
        )

    print(f"Registration exit code: {result.returncode}")
    print("Registry version created: NO")
    print("Registration blocked: YES")

    print("\n" + "=" * 45)
    print("TEST PASSED")
    print("Failed model correctly rejected.")
    print("=" * 45)


if __name__ == "__main__":
    test_failed_model()
