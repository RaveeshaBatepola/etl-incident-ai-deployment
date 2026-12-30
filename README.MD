
# AI-Powered ETL Failure Classification and Incident Summary System

## 1. Project Overview

This project implements an end-to-end AI deployment prototype
for identifying ETL pipeline failures and generating incident
summaries with recommended troubleshooting actions.

ETL pipelines frequently encounter operational failures related
to database connectivity, schema changes, access permissions,
and data quality. Manually investigating these failures can
increase incident resolution time.

The proposed system combines a custom machine learning classifier
with a managed foundation model to support initial incident
classification and troubleshooting.

The project demonstrates automated ML training, evaluation gates,
model registration, approval, CI/CD deployment, authenticated
inference, sensitive data protection, output validation, safety
guardrails, and dependency failure handling.

## 2. Project Objectives

- Automatically classify ETL pipeline error messages.
- Generate incident summaries and recommended actions.
- Implement an automated cloud-based ML training pipeline.
- Prevent poorly performing models from being registered.
- Maintain model versioning and explicit approval records.
- Deploy approved models through a separate CI/CD pipeline.
- Protect inference endpoints using API key authentication.
- Mask sensitive information before foundation model invocation.
- Validate foundation model responses.
- Handle unsafe inputs, unsafe outputs, and external API failures.
- Define and verify a rollback and recovery strategy.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.13 |
| Machine learning | Scikit-learn |
| Text representation | TF-IDF |
| Classification algorithm | Logistic Regression |
| Data processing | Pandas and NumPy |
| Model serialization | Joblib |
| Cloud ML pipeline | GitHub Actions |
| Model registry | GitHub Releases and JSON metadata |
| CI/CD | GitHub Actions |
| Cloud application hosting | Vercel |
| API framework | FastAPI |
| Foundation model provider | Groq |
| Foundation model | openai/gpt-oss-120b |
| Output validation | Pydantic |
| Automated testing | Pytest |
| Version control | Git and GitHub |

The project uses free-tier cloud services to demonstrate
AI deployment without requiring paid infrastructure.

## 4. System Architecture

The system consists of three main workflows:

1. Automated machine learning training and evaluation.
2. Approved model deployment through a separate CI/CD pipeline.
3. Authenticated inference with managed foundation model integration.

The architecture diagram will be available at:

### End-to-End System Architecture

![System Architecture](docs/architecture.png)

### High-Level Workflow

Synthetic Dataset
    -> ML Training
    -> Model Evaluation
    -> Evaluation Gate
    -> Model Registration
    -> Manual Approval
    -> CI/CD Deployment
    -> Vercel FastAPI Application

For incident analysis:

User Error Message
    -> API Authentication
    -> Sensitive Data Masking
    -> ML Classification
    -> Input Safety Validation
    -> Managed Foundation Model
    -> Output Schema Validation
    -> Output Safety Validation
    -> Incident Summary and Recommended Actions

If foundation model processing fails, the application returns
the ML classification together with safe predefined
troubleshooting recommendations.

## 5. Dataset

A synthetic dataset was generated specifically for this project
to avoid exposing confidential enterprise information.

Dataset location:

data/etl_errors.csv

The dataset contains 400 ETL error records distributed equally
across four categories.

| Error Category | Records |
|---|---:|
| Connection Error | 100 |
| Data Quality Error | 100 |
| Schema Error | 100 |
| Permission Error | 100 |
| Total | 400 |

The dataset was generated using 40 base error templates,
five ETL pipeline names, and two processing stages.

A template-level train-test split was used to prevent variations
of the same base error template from appearing in both the
training and testing datasets.

- Training records: 320
- Testing records: 80
- Train-test ratio: 80:20
- Random state: 42
- Duplicate records: 0
- Base template overlap: 0

## 6. Custom Machine Learning Model

The custom ML model uses TF-IDF text representation followed
by a Logistic Regression classifier.

The model predicts one of four ETL error categories.

The training process generates:

- candidate_model.joblib
- metrics.json
- confusion_matrix.csv

### Model Evaluation Results

| Metric | Result |
|---|---:|
| Accuracy | 87.50% |
| Macro Precision | 91.67% |
| Macro Recall | 87.50% |
| Macro F1-score | 86.67% |

The model correctly classified 70 out of 80 held-out
test records.

These results were obtained using synthetic data and should
not be interpreted as production-level performance.

## 7. Automated Cloud ML Pipeline

The machine learning pipeline is implemented using GitHub Actions.

Workflow:

.github/workflows/ml_training_pipeline.yml

The pipeline performs the following operations:

1. Checkout the repository.
2. Configure the Python environment.
3. Install dependencies.
4. Generate the synthetic dataset.
5. Train the custom ML model.
6. Evaluate model performance.
7. Execute the evaluation gate.
8. Upload evaluation evidence.
9. Publish the candidate model artifact only if the gate passes.

The training pipeline is independent of the application
deployment pipeline.

## 8. Evaluation and Registration Gate

The evaluation thresholds are defined in:

config/evaluation_config.json

| Metric | Minimum Threshold | Actual Result | Status |
|---|---:|---:|---|
| Accuracy | 75% | 87.50% | PASSED |
| Macro F1-score | 75% | 86.67% | PASSED |

A candidate model must satisfy both thresholds before it
becomes eligible for registration.

The evaluation gate produces a structured JSON result
and returns a non-zero exit code when evaluation fails.

## 9. Failed Model Evaluation

A deliberately weak model was created using a DummyClassifier
to demonstrate that the evaluation and registration controls
prevent an unacceptable model from being deployed.

| Metric | Failed Model Result |
|---|---:|
| Accuracy | 25.00% |
| Macro Precision | 6.25% |
| Macro Recall | 25.00% |
| Macro F1-score | 10.00% |

The failed candidate did not satisfy the evaluation thresholds.

The registration script rejected the failed candidate,
and no registry entry was created for the failed version.

This demonstrates that model registration is controlled by
evaluation results rather than allowing every trained model
to proceed to deployment.

## 10. Model Registry and Approval

GitHub Releases is used as a lightweight model artifact registry.

Registered model version:

v1.0.0

The registered model package contains:

- Serialized ML model
- Model metadata
- Evaluation metrics
- Evaluation gate result
- SHA-256 checksum recorded in metadata

A separate approval record is maintained in:

registry/approvals/v1.0.0.json

The model registration and approval processes are implemented
as separate operations.

The model is eligible for deployment only when:

- Registration status is REGISTERED.
- Evaluation gate status is PASSED.
- Approval status is APPROVED.
- Deployment eligibility is true.
- Model checksum verification succeeds.

Duplicate model version registration is also prevented.

Approval is performed manually by the project developer
for demonstration purposes.

Model release:

https://github.com/RaveeshaBatepola/etl-incident-ai-deployment/releases/tag/v1.0.0

## 11. Separate CI/CD Deployment Pipeline

Application deployment is managed through a separate
GitHub Actions workflow.

Workflow:

.github/workflows/cicd_deployment_pipeline.yml

The deployment pipeline performs:

1. Checkout the application source code.
2. Install dependencies.
3. Download the approved model artifact.
4. Verify model approval and checksum.
5. Execute automated API and foundation model tests.
6. Upload test reports.
7. Deploy the application to Vercel.
8. Verify the production health endpoint.

The pipeline does not train a new model during deployment.
It retrieves the previously registered and approved model.

## 12. Cloud Deployment

The FastAPI application is deployed on Vercel.

Production URL:

https://etl-incident-ai-deployment.vercel.app

Interactive API documentation:

https://etl-incident-ai-deployment.vercel.app/docs

Health endpoint:

https://etl-incident-ai-deployment.vercel.app/health

### API Endpoints

| Method | Endpoint | Authentication | Purpose |
|---|---|---|---|
| GET | / | No | Application information |
| GET | /health | No | Model and application health |
| POST | /predict | Yes | ML error classification |
| POST | /analyze | Yes | ML classification and incident analysis |

Authenticated endpoints require the X-API-Key HTTP header.

## 13. Managed Foundation Model Integration

The application integrates the openai/gpt-oss-120b foundation
model through the Groq managed inference API.

The custom ML model first predicts the ETL error category.

The sanitized error message and predicted category are then
provided to the foundation model to generate:

- A concise incident summary.
- Recommended troubleshooting actions.

The foundation model does not replace the custom ML classifier.

It provides additional incident interpretation and
troubleshooting assistance.

Successful foundation model invocation was verified locally
and through the deployed cloud application.

## 14. Sensitive Data Protection

Rule-based sensitive data masking is implemented in:

app/pii_service.py

The masking mechanism detects selected patterns including:

- Email addresses
- IP addresses
- Passwords and secrets
- API tokens
- Bearer tokens
- Connection credentials
- Phone numbers
- Card number patterns
- Labelled personal identifiers

Detected values are replaced with redaction placeholders
before the foundation model is invoked.

Example:

Original synthetic input:

Database connection timed out for admin@example.com
at 192.168.1.10 with password=Test123

Sanitized input:

Database connection timed out for [REDACTED_EMAIL]
at [REDACTED_IP_ADDRESS] with [REDACTED_SECRET]

Generated summaries and recommendations are also processed
through the masking mechanism before being returned.

Automated tests verify that selected sensitive values
are not passed to the foundation model invocation method.

The masking mechanism is rule-based and is not intended
to guarantee detection of every type of sensitive information.

## 15. Foundation Model Output Validation

Foundation model responses are required to follow a
structured JSON format containing:

- incident_summary
- recommended_actions

Pydantic is used to validate:

- Required fields
- Data types
- Summary length
- Recommended action length
- Number of recommended actions
- Unexpected fields

Invalid JSON and invalid response schemas are rejected.

The application returns a safe fallback response instead
of exposing invalid foundation model output.

## 16. Safety Guardrails

Safety guardrails are implemented in:

app/guardrails.py

Input guardrails identify selected patterns associated with:

- Prompt injection
- Requests to reveal system instructions
- Requests to expose credentials
- Security bypass attempts

Output guardrails identify selected unsafe recommendations
including destructive database commands and instructions
to disable security controls.

Unsafe inputs are blocked before foundation model invocation.

Unsafe generated responses are replaced with predefined
safe troubleshooting recommendations.

These controls demonstrate prototype-level safety measures
and are not comprehensive production security controls.

## 17. Dependency Failure Handling

The foundation model is treated as an external dependency.

The application handles invocation errors, timeouts,
invalid responses, and unavailable dependencies.

When the foundation model is unavailable, the application
continues to provide:

- Predicted ETL error category
- Classification confidence
- Approved model version
- Safe predefined incident summary
- Recommended troubleshooting actions
- Foundation model status
- Fallback indicator

Supported foundation model statuses:

| Status | Meaning |
|---|---|
| SUCCESS | Valid foundation model response |
| INPUT_BLOCKED | Unsafe input detected |
| INVALID_OUTPUT | Invalid JSON or response schema |
| UNSAFE_OUTPUT | Unsafe generated response detected |
| DEPENDENCY_UNAVAILABLE | External model invocation failed |

Dependency failure handling was verified through automated
tests using simulated foundation model failures.

## 18. Automated Testing

The application includes 20 automated tests.

| Test Category | Tests | Result |
|---|---:|---|
| ML API tests | 10 | PASSED |
| Foundation model tests | 10 | PASSED |
| Total | 20 | PASSED |

The tests cover:

- Application health
- API authentication
- Authenticated prediction
- Input validation
- Approved model version
- Successful incident analysis
- Sensitive data masking
- Sensitive data protection before invocation
- Prompt injection protection
- Invalid JSON rejection
- Invalid schema rejection
- Unsafe output rejection
- Dependency failure handling
- Generated output masking

Foundation model responses and failures are mocked during
automated testing to ensure repeatability and avoid external
API costs.

Live foundation model invocation was verified separately.

## 19. Rollback and Recovery Strategy

The application supports a manual rollback strategy.

If a new application deployment introduces unexpected
errors, a previously successful Vercel deployment can
be restored.

The recovery procedure is:

1. Identify the last successful production deployment.
2. Confirm the deployment is available for rollback.
3. Restore the previous deployment.
4. Verify the health endpoint.
5. Verify authenticated inference.
6. Verify the approved model version.

The approved model artifact can also be recovered from
GitHub Releases using the model download script.

Recovery verification checks the model registration status,
approval status, evaluation gate, and SHA-256 checksum.

Previous deployment availability and approved model
recoverability were verified.

An actual production rollback was not performed.

Only one approved ML model version currently exists.
Therefore, rollback between two different approved ML model
versions has not been demonstrated.

Automatic rollback is not implemented.

## 20. Local Installation

### Prerequisites

- Python 3.13
- Git
- Groq API key

### Clone the Repository

    git clone https://github.com/RaveeshaBatepola/etl-incident-ai-deployment.git

    cd etl-incident-ai-deployment

### Create a Virtual Environment

    python -m venv .venv

### Activate the Virtual Environment on Windows

    .venv\Scripts\Activate.ps1

### Install Dependencies

    python -m pip install -r requirements.txt

### Configure Environment Variables

Create a local .env file using .env.example as a template.

    API_KEY=replace_with_your_api_key
    MODEL_VERSION=v1.0.0
    GROQ_API_KEY=replace_with_your_groq_api_key
    GROQ_MODEL=openai/gpt-oss-120b

Replace the placeholders in the local .env file with
appropriate credentials.

Never commit the actual .env file to GitHub.

### Download the Approved Model

    python src/download_model.py

### Run the Application

    python -m uvicorn app.main:app --reload

Open:

http://127.0.0.1:8000/docs

### Run Automated Tests

    python -m pytest tests/ -v

## 21. Reproduce Model Training and Evaluation

Generate the dataset:

    python src/generate_data.py

Train the candidate model:

    python src/train_model.py

Execute the evaluation gate:

    python src/evaluation_gate.py

Train the deliberately weak candidate:

    python src/train_failed_model.py

Verify failed model registration prevention:

    python src/test_failed_model.py

Verify managed foundation model connectivity:

    python src/test_groq_connection.py

Local model training is intended for experimentation.

The deployed approved model was obtained from the
cloud training pipeline.

## 22. Security and Credential Management

Actual credentials are stored in local environment variables,
Vercel environment variables, and GitHub Actions secrets
as appropriate.

Security controls include:

- API key authentication
- Secret exclusion through .gitignore
- Placeholder-only .env.example
- GitHub push protection
- SSL certificate verification
- Model checksum verification
- Sensitive data masking
- Input and output guardrails

No real enterprise data is required for this prototype.

## 23. Technical Decisions and Limitations

The project prioritizes a reproducible, low-cost deployment
architecture suitable for an academic prototype.

Current limitations include:

- A relatively small synthetic dataset.
- Limited representation of real-world ETL errors.
- A single approved ML model version.
- A lightweight artifact registry rather than a dedicated
  managed ML registry.
- Manual approval by the project developer.
- Rule-based sensitive data detection and safety guardrails.
- Dependency on external foundation model availability.
- Free-tier cloud service resource and usage limitations.
- Manual rather than automatic rollback.

These limitations provide opportunities for future
production-oriented improvements.

## 24. Evidence and Documentation

Supporting evidence is maintained in:

docs/evidence/
### Supporting Documentation

- [System Architecture](docs/architecture.png)
- [Technical Decision Note](docs/technical_decision_note.md)
- [Assessment Evidence Index](docs/evidence_index.md)
- [Evidence Folder](docs/evidence/)
Cloud workflow executions:

https://github.com/RaveeshaBatepola/etl-incident-ai-deployment/actions

Registered model artifacts:

https://github.com/RaveeshaBatepola/etl-incident-ai-deployment/releases

Additional documentation to be included:

- System architecture diagram
- Technical decision note
- Evidence index
- Demonstration video link

## 25. Reused Components and Original Contributions

The project uses established open-source libraries and
managed cloud services, including Scikit-learn, FastAPI,
Pydantic, Pytest, GitHub Actions, Vercel, and Groq.

Project-specific implementation includes:

- Synthetic ETL error dataset generation.
- Template-level dataset splitting.
- Custom ETL error classification pipeline.
- Configurable evaluation and registration gates.
- Model registration and approval scripts.
- Model download and checksum verification.
- Separate training and deployment workflows.
- Authenticated inference endpoints.
- Sensitive data masking.
- Foundation model integration.
- Structured output validation.
- Input and output safety guardrails.
- Dependency failure handling.
- Automated test scenarios.

Generative AI assistance was used during implementation
and documentation preparation.

The implementation was executed, tested, configured,
and deployed by the project developer.

## 26. Conclusion

This project demonstrates an end-to-end AI deployment
prototype combining a custom machine learning model
with a managed foundation model.

The solution incorporates model lifecycle management,
automated evaluation, controlled registration, approval,
cloud deployment, authenticated inference, sensitive
data protection, safety validation, and dependency
failure handling.

The successful cloud deployment and automated tests
demonstrate the feasibility of the proposed approach
within a free-tier academic environment.

## Author

Raveesha Batepola

Master of Data Science and Artificial Intelligence


