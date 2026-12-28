
from pathlib import Path
import json
import sys
import math

# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

CONFIG_PATH = (
    PROJECT_ROOT / "config" / "evaluation_config.json"
)

METRICS_PATH = (
    PROJECT_ROOT / "models" / "metrics.json"
)

GATE_RESULT_PATH = (
    PROJECT_ROOT / "models" / "gate_result.json"
)


def evaluate_gate(metrics, config):

    accuracy = float(metrics["accuracy"])
    f1_score = float(metrics["f1_score"])

    min_accuracy = float(config["min_accuracy"])
    min_f1_score = float(config["min_f1_score"])

    # Validate metric and threshold values
    for value in [
        accuracy, f1_score,
        min_accuracy, min_f1_score
    ]:
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(
                "Metrics and thresholds must be between 0 and 1."
            )

    # Check evaluation criteria
    accuracy_passed = accuracy >= min_accuracy
    f1_passed = f1_score >= min_f1_score

    gate_passed = accuracy_passed and f1_passed

    result = {
        "accuracy": accuracy,
        "min_accuracy": min_accuracy,
        "accuracy_passed": accuracy_passed,
        "f1_score": f1_score,
        "min_f1_score": min_f1_score,
        "f1_passed": f1_passed,
        "gate_passed": gate_passed,
        "status": (
            "PASSED" if gate_passed else "FAILED"
        )
    }

    return result


def main():

    # Remove any previous gate result
    GATE_RESULT_PATH.unlink(missing_ok=True)

    try:

        # Load evaluation configuration
        with open(CONFIG_PATH, "r") as file:
            config = json.load(file)

        # Load model evaluation metrics
        with open(METRICS_PATH, "r") as file:
            metrics = json.load(file)

        # Evaluate the candidate model
        result = evaluate_gate(metrics, config)

        # Display evaluation results
        print("\nMODEL REGISTRATION GATE")
        print("=" * 45)

        print(f"Accuracy: {result['accuracy']:.2%}")
        print(
            f"Required accuracy: "
            f"{result['min_accuracy']:.2%}"
        )
        print(
            f"Accuracy check: "
            f"{'PASS' if result['accuracy_passed'] else 'FAIL'}"
        )

        print(f"\nF1-score: {result['f1_score']:.2%}")
        print(
            f"Required F1-score: "
            f"{result['min_f1_score']:.2%}"
        )
        print(
            f"F1-score check: "
            f"{'PASS' if result['f1_passed'] else 'FAIL'}"
        )

        # Save gate results
        with open(GATE_RESULT_PATH, "w") as file:
            json.dump(result, file, indent=4)

        print("\n" + "=" * 45)

        if result["gate_passed"]:

            print("REGISTRATION GATE: PASSED")
            print("Model is eligible for registration.")

            sys.exit(0)

        else:

            print("REGISTRATION GATE: FAILED")
            print("Model registration is blocked.")

            sys.exit(1)

    except Exception as error:

        print(f"Evaluation gate error: {error}")
        print("Model registration is blocked.")

        sys.exit(1)


if __name__ == "__main__":
    main()
