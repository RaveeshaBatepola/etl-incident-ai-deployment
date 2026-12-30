
# Assessment Evidence Index

## Project

AI-Powered ETL Failure Classification and Incident Summary System

This document maps the implementation and supporting evidence
to the Applied AI Deployment assessment requirements.

## 1. Custom Machine Learning Deployment

### 1.1 Successful Cloud ML Training Pipeline

- [Successful cloud training pipeline](evidence/05_cloud_pipeline_success.png)
- [Cloud training results](evidence/05_cloud_training_results.png)
- [Evaluation gate passed](evidence/05_cloud_gate_pass.png)
- [Cloud candidate artifacts](evidence/05_cloud_artifacts.png)

Implementation:
- [ML training workflow](../.github/workflows/ml_training_pipeline.yml)
- [Dataset generation](../src/generate_data.py)
- [Model training](../src/train_model.py)

Result:
- Accuracy: 87.50%
- Macro F1-score: 86.67%
- Evaluation gate: PASSED

### 1.2 Evaluation Gate and Failed Model Prevention

- [Failed model training](evidence/07_failed_model_training.png)
- [Failed evaluation gate](evidence/07_failed_evaluation_gate.png)
- [Failed model registration blocked](evidence/07_failed_model_registration_blocked.png)
- [Failed model metrics](evidence/07_failed_model_metrics.json)
- [Failed gate result](evidence/07_failed_gate_result.json)

Implementation:
- [Evaluation configuration](../config/evaluation_config.json)
- [Evaluation gate](../src/evaluation_gate.py)
- [Failed model training](../src/train_failed_model.py)
- [Failed model registration test](../src/test_failed_model.py)

Result:
The deliberately weak model achieved 25% accuracy and
10% macro F1-score. Registration was blocked.

### 1.3 Model Registration, Versioning and Approval

- [Model registration](evidence/06_model_registration.png)
- [Approval cancelled](evidence/06_model_approval_cancelled.png)
- [Successful approval](evidence/06_model_approval_success.png)
- [Approval record](evidence/06_model_approval_record.png)
- [Approved GitHub release](evidence/06_approved_github_release.png)

Implementation:
- [Model registration script](../src/register_model.py)
- [Model approval script](../src/approve_model.py)
- [Approval record](../registry/approvals/v1.0.0.json)

Registered model:
[v1.0.0 GitHub Release](https://github.com/RaveeshaBatepola/etl-incident-ai-deployment/releases/tag/v1.0.0)

Result:
- Registration status: REGISTERED
- Evaluation gate: PASSED
- Approval status: APPROVED
- Deployment eligibility: true

GitHub Releases is used as a lightweight model artifact registry.

### 1.4 Separate CI/CD Deployment

- [Approved model download](evidence/09_approved_model_download.png)
- [Downloaded model tests](evidence/09_downloaded_model_tests.png)
- [Initial successful CI/CD deployment](evidence/09_cicd_pipeline_success.png)
- [Vercel production deployment](evidence/09_vercel_production_deployment.png)
- [Updated successful CI/CD deployment](evidence/10_updated_cicd_pipeline_success.png)
- [Cloud automated tests passed](evidence/10_cloud_automated_tests_passed.png)

Implementation:
- [CI/CD deployment workflow](../.github/workflows/cicd_deployment_pipeline.yml)
- [Approved model download script](../src/download_model.py)

Cloud workflow executions:
[GitHub Actions](https://github.com/RaveeshaBatepola/etl-incident-ai-deployment/actions)

Result:
The deployment pipeline retrieves the approved model,
verifies its integrity, executes automated tests,
deploys the application and verifies production health.

### 1.5 Authenticated Inference

- [Application startup](evidence/08_api_startup.png)
- [Approved model loading](evidence/08_approved_model_loading.png)
- [Authenticated prediction](evidence/08_authenticated_prediction.png)
- [Unauthorized request rejection](evidence/08_unauthorized_request.png)
- [Invalid input validation](evidence/08_invalid_input_validation.png)
- [Local health endpoint](evidence/08_health_endpoint.png)
- [Automated API tests](evidence/08_automated_api_tests.png)
- [API test report](evidence/08_api_test_report.xml)
- [Cloud authenticated prediction](evidence/09_cloud_authenticated_prediction.png)
- [Cloud unauthorized request](evidence/09_cloud_unauthorized_request.png)
- [Cloud health check](evidence/09_cloud_health_check.png)
- [Cloud Swagger interface](evidence/09_cloud_swagger_ui.png)

Implementation:
- [FastAPI application](../app/main.py)
- [Model service](../app/model_service.py)
- [API tests](../tests/test_api.py)

Live application:
[Swagger API](https://etl-incident-ai-deployment.vercel.app/docs)

Result:
Authenticated inference and unauthorized request
rejection were verified locally and in the cloud.

### 1.6 Rollback and Recovery

- [Previous deployment and rollback availability](evidence/15_rollback_availability.png)
- [Approved model recovery](evidence/15_approved_model_recovery.png)

Result:
Previous deployment availability and approved model
recoverability were verified.

An actual production rollback was not executed.
Only one approved ML model version currently exists.

## 2. Managed Foundation Model Integration

### 2.1 Successful Foundation Model Invocation

- [Successful cloud foundation model invocation](evidence/11_cloud_foundation_model_success.png)

Implementation:
- [Foundation model service](../app/llm_service.py)
- [Foundation model connection test](../src/test_groq_connection.py)

Provider: Groq

Model: openai/gpt-oss-120b

Result:
Successful cloud incident analysis with generated
summaries and recommended actions.

### 2.2 Output Validation

- [Foundation model safety tests](evidence/14_foundation_model_safety_tests.png)
- [Foundation model test report](evidence/14_foundation_model_test_report.xml)

Implementation:
- [Response schemas](../app/schemas.py)
- [Foundation model service](../app/llm_service.py)
- [Foundation model tests](../tests/test_llm.py)

Verified scenarios:
- Invalid JSON rejection
- Invalid schema rejection
- Safe fallback response generation

### 2.3 Sensitive Data Protection

- [Cloud PII protection](evidence/12_cloud_pii_protection.png)
- [Foundation model safety tests](evidence/14_foundation_model_safety_tests.png)
- [Foundation model test report](evidence/14_foundation_model_test_report.xml)

Implementation:
- [Sensitive data masking](../app/pii_service.py)
- [Foundation model tests](../tests/test_llm.py)

Verified scenarios:
- Sensitive data masking
- Masking before foundation model invocation
- Generated output masking

### 2.4 Safety Guardrails

- [Cloud prompt injection blocked](evidence/13_cloud_prompt_injection_blocked.png)
- [Foundation model safety tests](evidence/14_foundation_model_safety_tests.png)

Implementation:
- [Safety guardrails](../app/guardrails.py)
- [Foundation model tests](../tests/test_llm.py)

Verified scenarios:
- Prompt injection rejection
- Unsafe generated output rejection
- Safe fallback recommendations

### 2.5 Dependency Failure Handling

- [Foundation model safety tests](evidence/14_foundation_model_safety_tests.png)
- [Foundation model test report](evidence/14_foundation_model_test_report.xml)

Implementation:
- [Foundation model service](../app/llm_service.py)
- [Dependency failure test](../tests/test_llm.py)

Result:
Simulated dependency failure was handled successfully.
The application retained ML classification and returned
safe predefined troubleshooting recommendations.

A real external service outage was not required.

## 3. Complete Automated Test Results

- [Complete automated test results](evidence/14_complete_test_report.png)
- [Complete XML test report](evidence/14_complete_test_report.xml)
- [Cloud automated test results](evidence/10_cloud_automated_tests_passed.png)

| Test Category | Passed |
|---|---:|
| Custom ML API tests | 10/10 |
| Foundation model tests | 10/10 |
| Total | 20/20 |

## 4. Implementation Challenges

The following evidence documents deployment challenges
encountered and resolved during implementation.

- [Initial CI/CD build failure](evidence/09_cicd_initial_build_failure.png)
- [Deployment bundle size failure](evidence/09_cicd_bundle_size_failure.png)
- [Successful corrected deployment](evidence/09_cicd_pipeline_success.png)

## 5. Project Documentation

- [Project README](../README.md)
- [System architecture diagram](architecture.png)
- [Technical decision note](technical_decision_note.md)

## 6. Demonstration Video

The demonstration video link will be added after recording.

## 7. Evidence Limitations

The dataset and incident messages are synthetic.

Foundation model failure and invalid output scenarios
were verified through automated simulation.

Rollback availability and model recovery were verified
without executing an actual production rollback.

The sensitive data masking and guardrails demonstrate
selected prototype-level safety controls rather than
comprehensive production-grade security.
