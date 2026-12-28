
from pathlib import Path
import random
import pandas as pd

# Ensure reproducibility
random.seed(42)

# Synthetic ETL error templates
error_templates = {
    "Connection Error": [
        "Database connection timed out",
        "Unable to connect to source database",
        "Network connection interrupted",
        "Connection refused by target server",
        "Database server is unreachable",
        "Connection reset during data extraction",
        "Failed to establish database connection",
        "Network timeout during data transfer",
        "Source server is not responding",
        "Database connection unexpectedly closed"
    ],

    "Data Quality Error": [
        "Null value found in mandatory column",
        "String or binary data would be truncated",
        "Invalid date format in source record",
        "Duplicate records detected",
        "Numeric value exceeds allowed precision",
        "Invalid data type conversion",
        "Missing mandatory field in source data",
        "Invalid email format detected",
        "Data validation failed for source record",
        "Unexpected empty value in required field"
    ],

    "Schema Error": [
        "Invalid column name in source table",
        "Source table does not exist",
        "Column mapping mismatch detected",
        "Target table schema has changed",
        "Required column missing from source schema",
        "Unexpected column in source file",
        "Source and target column counts do not match",
        "Table definition mismatch",
        "Referenced database object does not exist",
        "Column definition changed in source system"
    ],

    "Permission Error": [
        "Access denied to storage account",
        "Insufficient database privileges",
        "User is not authorized to access resource",
        "Permission denied while reading source file",
        "Authentication failed for service account",
        "Unauthorized access to target database",
        "Write permission denied on target table",
        "Access token has expired",
        "Invalid credentials for source system",
        "Service account lacks required permissions"
    ]
}

# Synthetic pipeline names
pipelines = [
    "customer_load",
    "vendor_load",
    "product_load",
    "sales_load",
    "inventory_load"
]

# Synthetic execution stages
stages = [
    "extraction",
    "transformation"
]

records = []

# Generate 100 unique combinations per category
for category, templates in error_templates.items():

    for template in templates:
        for pipeline in pipelines:
            for stage in stages:

                error_message = (
                    f"{template} in pipeline "
                    f"{pipeline} during {stage}."
                )

                records.append({
                    "error_message": error_message,
                    "category": category
                })

# Convert records into a DataFrame
df = pd.DataFrame(records)

# Shuffle the dataset
df = df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

# Resolve project directory
project_root = Path(__file__).resolve().parents[1]

# Create data directory if necessary
data_dir = project_root / "data"
data_dir.mkdir(exist_ok=True)

# Save dataset
output_path = data_dir / "etl_errors.csv"
df.to_csv(output_path, index=False)

# Display dataset information
print("Dataset generated successfully!")
print(f"Total records: {len(df)}")
print(f"Duplicate records: {df.duplicated().sum()}")

print("\nCategory distribution:")
print(df["category"].value_counts())

print("\nSample records:")
print(df.head())

print(f"\nDataset saved to: {output_path}")
