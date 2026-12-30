# Original User Request

## Initial Request — 2026-11-02T07:17:45Z

Use Boost as the primary project orchestrator and Teamwork to organize and delegate specialized development tasks to suitable agents, coordinating all agents through a shared implementation plan. Build a functional prototype of an integrated, runnable FastAPI backend and Flutter Android application for crop leaf disease detection, soil health assessment, and precision fertilizer recommendation across Cumin, Castor, Papaya, Guava, and Brinjal crops.

Working directory: d:\cnn_model\crop_diagnostic_app
Integrity mode: development

## Context and Existing Assets
- Existing Workspace: `d:\cnn_model`
- Crops: Cumin, Castor, Papaya, Guava, Brinjal.
- Existing Models:
  1. Leaf Disease CNN: 40 classes, saved at `models/efficientnetb0/efficientnetb0_final_savedmodel` and `models/cnn/cnn_baseline.h5`.
  2. Soil Health XGBoost (Model 1): `models/xgb_soil_health_best.joblib` (23 features, Soil_Status_Binary target: 0=Unhealthy, 1=Healthy).
  3. Precision Fertilizer XGBoost (Model 2): `models/xgb_fertilizer_recommendation_best.joblib` (55 features, 9 intervention classes).
- Knowledge Base: `fertilizer_knowledge_base.csv` (122 validated crop diagnostic rules).
- Existing decision-level integration and recommendation logic: `integration.py` and `recommendation_engine.py`.
- Automated test suite: `test_integration.py`.
- Documentation: `DECISION_INTEGRATION_GUIDE.md`.

## Requirements

### R1. Dedicated Project Directory & Asset Isolation
Create a dedicated project directory `crop_diagnostic_app` inside `d:\cnn_model` and perform all development inside it. Copy the required trained model files, knowledge base CSV, and reference integration modules from `d:\cnn_model` into this project directory. Do not retrain or replace existing trained models without authorization.

### R2. Architecture & Multi-Agent Workstreams
Establish shared API contracts, data schemas, and integration interfaces before parallel development. Coordinate development across specialized workstreams:
1. Project inspection and existing ML model analysis.
2. FastAPI backend and ML inference integration.
3. Flutter application UI/UX and multilingual implementation.
4. Local database, file storage, and API integration.
5. Testing, debugging, Android configuration, and APK preparation.
Assign clear ownership of files and modules. Require agents to report completed work, modified files, dependencies, and unresolved issues. Review and integrate all contributions, resolve integration conflicts, and run end-to-end tests before declaring completion. Do not fabricate model performance, predictions, test results, or agronomic recommendations.

### R3. FastAPI Backend & ML Inference Integration
Implement a runnable FastAPI backend service that loads the copied models (`efficientnetb0`, `xgb_soil_health_best.joblib`, `xgb_fertilizer_recommendation_best.joblib`) and `fertilizer_knowledge_base.csv`. Expose REST API endpoints for:
- Leaf disease diagnosis from uploaded leaf images.
- Soil health classification from soil features.
- Precision fertilizer recommendations combining soil and crop parameters.
- Unified comprehensive assessment incorporating both leaf disease detection and soil/fertilizer recommendations.

### R4. Flutter Mobile Application UI/UX & Multilingual Support
Implement a responsive Flutter mobile application supporting English, Hindi, and Gujarati. The UI must provide:
- Crop selection (Cumin, Castor, Papaya, Guava, Brinjal).
- Leaf disease diagnosis via image upload or camera capture simulation.
- Soil parameter input forms.
- Clear presentation of diagnostic outcomes and agronomic recommendations.
- Language switcher allowing users to toggle between English, Hindi, and Gujarati.

### R5. Local Database & File Storage
Implement SQLite database storage and local disk file storage:
- SQLite for local caching and history of queries, diagnostic reports, and recommendations.
- Local file storage for uploaded/captured crop leaf images and generated report assets.

### R6. Testing, Android Configuration & Packaging
Provide automated test suites verifying ML inference, FastAPI endpoints, and client-backend integration. Provide complete Android build configuration (Gradle, AndroidManifest) and build scripts for the Flutter project, building a runnable `.apk` package if Android/Flutter build tools are present in the environment.

## Acceptance Criteria

### Project Setup & Model Preservation
- [ ] A dedicated project folder `crop_diagnostic_app` is established inside `d:\cnn_model` containing the project codebase.
- [ ] Required trained models and `fertilizer_knowledge_base.csv` are copied into the project directory and loaded without retraining or modification.

### FastAPI Backend & Inference Endpoints
- [ ] FastAPI backend service starts and exposes functional endpoints for leaf disease inference, soil health prediction, and fertilizer recommendations.
- [ ] Endpoints handle valid inputs and return agronomic recommendations consistent with the existing knowledge base and models.
- [ ] Automated tests for API endpoints pass.

### Flutter Mobile Application & Multilingual Localization
- [ ] Flutter application codebase is structured, complete, and runnable.
- [ ] UI supports English, Hindi, and Gujarati with active language switching.
- [ ] UI provides screens for image submission, soil feature input, and display of combined diagnostic recommendations.
- [ ] Flutter application communicates with the FastAPI backend endpoints.

### Storage & Persistence
- [ ] SQLite database stores user diagnostic records and query history.
- [ ] Local disk storage manages image files and output assets.

### Integration & Verification
- [ ] Existing logic verification (based on `test_integration.py`) and new backend/integration tests execute successfully.
- [ ] Android build configuration files (Gradle scripts, manifest) are configured; `.apk` file is built if the local environment has the Android/Flutter SDK installed.
