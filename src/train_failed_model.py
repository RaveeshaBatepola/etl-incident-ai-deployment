
from pathlib import Path
import json
import joblib
import pandas as pd

from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "etl_errors.csv"

OUTPUT_DIR = (
    PROJECT_ROOT / "models" / "failed_candidate"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def train_failed_model():

    # Load synthetic dataset
    df = pd.read_csv(DATA_PATH)

    # Identify the error message and category columns
    message_col = "error_message"
    label_col = "category"

    # Extract base templates to prevent data leakage
    df["template"] = df[message_col].str.split(
        " in pipeline ", n=1
    ).str[0]

    templates = df[
        ["template", label_col]
    ].drop_duplicates()

    # Use the same template-level splitting strategy
    train_templates, test_templates = train_test_split(
        templates,
        test_size=0.2,
        random_state=42,
        stratify=templates[label_col]
    )

    train_df = df[
        df["template"].isin(train_templates["template"])
    ]

    test_df = df[
        df["template"].isin(test_templates["template"])
    ]

    X_train = train_df[message_col]
    y_train = train_df[label_col]

    X_test = test_df[message_col]
    y_test = test_df[label_col]

    # Train an intentionally weak baseline
    model = DummyClassifier(
        strategy="most_frequent",
        random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    # Evaluate the weak model
    metrics = {
        "accuracy": float(
            accuracy_score(y_test, predictions)
        ),
        "precision": float(
            precision_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            )
        ),
        "recall": float(
            recall_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            )
        ),
        "f1_score": float(
            f1_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            )
        ),
        "training_records": len(train_df),
        "testing_records": len(test_df)
    }

    # Save the failed candidate model
    joblib.dump(
        model,
        OUTPUT_DIR / "candidate_model.joblib"
    )

    # Save evaluation metrics
    with open(
        OUTPUT_DIR / "metrics.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(metrics, file, indent=4)

    # Save confusion matrix
    labels = sorted(y_test.unique())

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=labels
    )

    pd.DataFrame(
        matrix,
        index=labels,
        columns=labels
    ).to_csv(
        OUTPUT_DIR / "confusion_matrix.csv"
    )

    print("\nFAILED MODEL EXPERIMENT")
    print("=" * 45)
    print("Model: DummyClassifier")
    print("Strategy: Most frequent class")
    print(f"Training records: {len(train_df)}")
    print(f"Testing records: {len(test_df)}")
    print(f"Accuracy: {metrics['accuracy']:.2%}")
    print(f"Precision: {metrics['precision']:.2%}")
    print(f"Recall: {metrics['recall']:.2%}")
    print(f"F1-score: {metrics['f1_score']:.2%}")
    print(f"\nOutput directory: {OUTPUT_DIR}")
    print("=" * 45)


if __name__ == "__main__":
    train_failed_model()
