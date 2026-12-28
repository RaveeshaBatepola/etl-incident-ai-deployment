
from pathlib import Path
import json
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "etl_errors.csv"
MODEL_DIR = PROJECT_ROOT / "models"

MODEL_DIR.mkdir(exist_ok=True)

# 2. Load the dataset
df = pd.read_csv(DATA_PATH)

print("Dataset loaded successfully.")
print(f"Total records: {len(df)}")

# 3. Extract base error templates
df["base_template"] = (
    df["error_message"]
    .str.split(" in pipeline ", n=1)
    .str[0]
)

# Get unique templates and their categories
templates = df[
    ["base_template", "category"]
].drop_duplicates()

# 4. Split unique templates into training and testing
train_templates, test_templates = train_test_split(
    templates,
    test_size=0.20,
    random_state=42,
    stratify=templates["category"]
)

train_df = df[
    df["base_template"].isin(
        train_templates["base_template"]
    )
]

test_df = df[
    df["base_template"].isin(
        test_templates["base_template"]
    )
]

# Verify there is no template overlap
assert not (
    set(train_df["base_template"])
    & set(test_df["base_template"])
), "Data leakage detected!"

# 5. Define input features and target labels
X_train = train_df["error_message"]
y_train = train_df["category"]

X_test = test_df["error_message"]
y_test = test_df["category"]

print(f"\nTraining records: {len(X_train)}")
print(f"Testing records: {len(X_test)}")
print("Template overlap: 0")

# 6. Create the ML pipeline
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            stop_words="english"
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            random_state=42
        )
    )
])

# 7. Train the model
print("\nTraining model...")

model.fit(X_train, y_train)

print("Model training completed.")

# 8. Generate predictions
y_pred = model.predict(X_test)

# 9. Evaluate the model
metrics = {
    "accuracy": float(
        accuracy_score(y_test, y_pred)
    ),
    "precision": float(
        precision_score(
            y_test,
            y_pred,
            average="macro",
            zero_division=0
        )
    ),
    "recall": float(
        recall_score(
            y_test,
            y_pred,
            average="macro",
            zero_division=0
        )
    ),
    "f1_score": float(
        f1_score(
            y_test,
            y_pred,
            average="macro",
            zero_division=0
        )
    ),
    "training_records": len(X_train),
    "testing_records": len(X_test)
}

print("\nModel Evaluation Results")
print("-" * 40)

for name, value in metrics.items():
    print(f"{name}: {value}")

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0
    )
)

# 10. Generate confusion matrix
labels = sorted(df["category"].unique())

cm = confusion_matrix(
    y_test,
    y_pred,
    labels=labels
)

cm_df = pd.DataFrame(
    cm,
    index=labels,
    columns=labels
)

print("\nConfusion Matrix:")
print(cm_df)

# 11. Save the trained candidate model
model_path = MODEL_DIR / "candidate_model.joblib"

joblib.dump(model, model_path)

# 12. Save evaluation metrics
metrics_path = MODEL_DIR / "metrics.json"

with open(metrics_path, "w") as file:
    json.dump(metrics, file, indent=4)

# Save confusion matrix
cm_df.to_csv(
    MODEL_DIR / "confusion_matrix.csv"
)

print(f"\nCandidate model saved to: {model_path}")
print(f"Metrics saved to: {metrics_path}")

# 13. Test with new error messages
sample_errors = [
    "Unable to establish connection to database",
    "Duplicate customer records found",
    "Invalid column name in target table",
    "User does not have permission to read file"
]

print("\nSample Predictions:")
print("-" * 40)

for error in sample_errors:
    prediction = model.predict([error])[0]

    print(f"Error: {error}")
    print(f"Prediction: {prediction}\n")

print("Model training and evaluation completed.")
