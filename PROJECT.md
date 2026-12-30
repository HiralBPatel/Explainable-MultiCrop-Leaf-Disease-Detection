# Project: crop_diagnostic_app

## Architecture
`crop_diagnostic_app` is a modular, production-ready crop diagnostic and precision agronomy platform comprising a Python FastAPI REST backend with embedded machine learning inference pipelines and a responsive Flutter mobile client supporting multilingual localization (English, Hindi, Gujarati), local SQLite caching, disk asset storage, and complete Android build configuration.

### Data Flow & Component Architecture
```
[Flutter Mobile App (Android/Web)]
       │
       ├── Multilingual UI (EN, HI, GU)
       ├── Local SQLite Cache (Query history, offline reports)
       ├── Local Asset Storage (Camera/Gallery leaf images)
       └── HTTP / REST Client (Dio / http)
             │ (JSON / Multipart HTTP)
             ▼
[FastAPI Backend Service (`crop_diagnostic_app/backend`)]
       ├── Routers:
       │     ├── /api/v1/health (System status, model readiness)
       │     ├── /api/v1/leaf (Leaf disease image upload, Grad-CAM generation)
       │     ├── /api/v1/soil (Soil health assessment, SHAP attribution, median imputation)
       │     ├── /api/v1/fertilizer (Precision fertilizer recommendation)
       │     ├── /api/v1/unified (Comprehensive multimodal assessment + conflict resolution)
       │     └── /api/v1/history (Diagnostic query caching & history queries)
       │
       ├── ML Inference Engine:
       │     ├── Leaf Disease: EfficientNetB0 SavedModel (40 classes, 256x256x3)
       │     ├── Soil Health: Standalone XGBClassifier (23 features, binary 0=Unhealthy, 1=Healthy)
       │     ├── Precision Fertilizer: Standalone XGBClassifier (55 features, 9 intervention classes)
       │     └── Knowledge Base: 122 validated agronomic rules (`fertilizer_knowledge_base.csv`)
       │
       └── Storage & Persistence:
             ├── SQLite Database: `data/crop_diagnostics.db` (WAL mode, schema versioned)
             └── Local File Storage: `data/uploads/` (images) & `data/reports/` (Grad-CAM heatmaps)
```

## Feature Inventory
| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| 1 | Dedicated Directory & Asset Isolation | Create `crop_diagnostic_app` with isolated `backend/` and `mobile_app/`; copy all ML models, KB CSV, and reference schemas without retraining | M1 | ORIGINAL_REQUEST §R1 |
| 2 | SQLite Database & Local Storage | Design SQLite schema for query history, diagnostic records, and file storage for uploaded leaf images and Grad-CAM assets | M1 | ORIGINAL_REQUEST §R5 |
| 3 | Leaf Disease Inference Endpoint | FastAPI endpoint (`/api/v1/leaf/diagnose`) processing image uploads via EfficientNetB0 SavedModel and returning diagnosis + Grad-CAM heatmap | M2 | ORIGINAL_REQUEST §R3 |
| 4 | Soil Health Inference Endpoint | FastAPI endpoint (`/api/v1/soil/assess`) classifying soil health with XGBoost (23 features, median imputation for missing sensors) | M2 | ORIGINAL_REQUEST §R3 |
| 5 | Fertilizer Recommendation Endpoint | FastAPI endpoint (`/api/v1/fertilizer/recommend`) predicting 9 intervention classes using XGBoost (55 features) and KB CSV rules | M2 | ORIGINAL_REQUEST §R3 |
| 6 | Unified Multimodal Assessment Endpoint | FastAPI endpoint (`/api/v1/unified/assess`) orchestrating 6-stage decision pipeline: pairing check, crop mismatch, low confidence (<60%), biotic fertilizer suppression, salinity/nutrient lockout resolution | M2 | ORIGINAL_REQUEST §R3 |
| 7 | History & Diagnostic Record Endpoints | FastAPI endpoints (`/api/v1/history`) to query and retrieve historical diagnoses and recommendations stored in SQLite | M2 | ORIGINAL_REQUEST §R5 |
| 8 | Flutter Project & Android Configuration | Setup Flutter mobile project with pubspec dependencies, assets, Android Gradle scripts, AndroidManifest permissions (Camera, Internet, Storage) | M3 | ORIGINAL_REQUEST §R4, R6 |
| 9 | Multilingual Localization (EN, HI, GU) | Localization architecture with language switcher toggling English, Hindi, and Gujarati dynamically | M3 | ORIGINAL_REQUEST §R4 |
| 10 | Flutter Crop Selection & Diagnosis UI | Crop selector (Cumin, Castor, Papaya, Guava, Brinjal), leaf image upload/camera simulation, soil parameter forms, unified results display | M3 | ORIGINAL_REQUEST §R4 |
| 11 | Flutter API Client & Offline SQLite Cache | Mobile HTTP service connecting to FastAPI backend and sqflite local caching of diagnostic history | M3 | ORIGINAL_REQUEST §R4, R5 |
| 12 | Automated Backend & ML Integration Tests | Comprehensive unit and integration test suite asserting API endpoints, ML inference accuracy, and 10 integration rules | M4 | ORIGINAL_REQUEST §R6 |
| 13 | End-to-End Integration & APK Build | Verification of client-backend workflows, Flutter analyze/test execution, and Gradle Android APK compilation | M4 | ORIGINAL_REQUEST §R6 |
| 14 | E2E Testing Suite (Tiers 1-4) | Opaque-box requirement-driven test suite validating API contracts, boundary values, pairwise combinations, and real-world scenarios | E2E Track | ORIGINAL_REQUEST §Acceptance Criteria |

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | Workspace Isolation & Storage Infrastructure | Establish `crop_diagnostic_app`, copy trained models and CSV, create SQLite database schema and local asset storage directories | none | PLANNED |
| M2 | FastAPI Backend & ML Inference Engine | Implement FastAPI REST backend, model loading, decision engine with Brinjal benchmark fix and typo normalization, SQLite endpoints | M1 | PLANNED |
| M3 | Flutter Mobile Application & Multilingual UI | Implement responsive Flutter mobile app with EN/HI/GU localization, crop selector, diagnosis screens, API service, SQLite cache, Android Gradle setup | M2 | PLANNED |
| M4 | Integration Verification & Android Packaging | Run integration test suite, verify 10 agronomic rules, perform Flutter test/analyze, and build Android APK package | M3 | PLANNED |
| E2E | Opaque-Box E2E Testing Track | Independent requirement-driven test suite (Tiers 1-4) published via `TEST_READY.md` | M2 | PLANNED |

## Code Layout
```
d:\cnn_model\crop_diagnostic_app\
├── backend\
│   ├── app\
│   │   ├── __init__.py
│   │   ├── main.py                     # FastAPI application entrypoint
│   │   ├── config.py                   # Configuration and paths
│   │   ├── database.py                 # SQLite database connection & schema
│   │   ├── models\                     # Pydantic request/response schemas
│   │   │   ├── __init__.py
│   │   │   ├── leaf.py
│   │   │   ├── soil.py
│   │   │   ├── fertilizer.py
│   │   │   └── unified.py
│   │   ├── routers\                    # API route handlers
│   │   │   ├── __init__.py
│   │   │   ├── health.py
│   │   │   ├── leaf.py
│   │   │   ├── soil.py
│   │   │   ├── fertilizer.py
│   │   │   └── unified.py
│   │   │   └── history.py
│   │   └── services\                   # Core business & ML logic
│   │       ├── __init__.py
│   │       ├── model_loader.py         # Loads EfficientNetB0, XGBoost models
│   │       ├── leaf_service.py         # CNN inference & Grad-CAM generation
│   │       ├── soil_service.py         # XGBoost soil health & imputation
│   │       ├── fertilizer_service.py   # Precision fertilizer & KB lookup
│   │       └── decision_engine.py      # 6-stage cross-modal conflict resolution
│   ├── data\
│   │   ├── crop_diagnostics.db         # SQLite persistent database
│   │   ├── uploads\                    # Uploaded leaf images
│   │   └── reports\                    # Grad-CAM heatmap outputs
│   ├── ml_models\                      # Isolated copied models
│   │   ├── efficientnetb0_savedmodel\  # SavedModel protobuf & variables
│   │   ├── xgb_soil_health_best.joblib
│   │   ├── xgb_soil_health_best.json
│   │   ├── xgb_fertilizer_best.joblib
│   │   ├── xgb_fertilizer_best.json
│   │   ├── fertilizer_knowledge_base.csv (122 rules)
│   │   └── label_encoding.json
│   ├── tests\                          # Automated backend test suite
│   │   ├── __init__.py
│   │   ├── test_api_endpoints.py
│   │   ├── test_ml_inference.py
│   │   └── test_decision_integration.py
│   ├── requirements.txt
│   └── run_server.py
│
├── mobile_app\
│   ├── pubspec.yaml
│   ├── assets\
│   │   ├── i18n\
│   │   │   ├── en.json                 # English translations
│   │   │   ├── hi.json                 # Hindi translations
│   │   │   └── gu.json                 # Gujarati translations
│   │   └── images\
│   │       └── placeholder.png
│   ├── lib\
│   │   ├── main.dart                   # Application entrypoint
│   │   ├── config\
│   │   │   ├── api_config.dart
│   │   │   └── app_theme.dart
│   │   ├── l10n\
│   │   │   └── app_localizations.dart  # Multilingual translation manager
│   │   ├── models\
│   │   │   ├── diagnostic_report.dart
│   │   │   └── soil_input.dart
│   │   ├── providers\
│   │   │   ├── language_provider.dart  # Active locale state
│   │   │   └── diagnostic_provider.dart# Assessment & history state
│   │   ├── services\
│   │   │   ├── api_service.dart        # REST API client
│   │   │   └── database_service.dart   # Local SQLite caching
│   │   ├── screens\
│   │   │   ├── home_screen.dart        # Crop selection & dashboard
│   │   │   ├── leaf_diagnosis_screen.dart # Image upload/capture simulation
│   │   │   ├── soil_assessment_screen.dart # Soil parameter inputs
│   │   │   ├── unified_report_screen.dart  # Integrated outcomes & advisory
│   │   │   └── history_screen.dart     # Historical diagnoses
│   │   └── widgets\
│   │       ├── crop_card.dart
│   │       ├── language_selector.dart
│   │       └── advisory_card.dart
│   ├── android\                        # Android build configuration
│   │   ├── build.gradle
│   │   ├── app\
│   │   │   ├── build.gradle
│   │   │   └── src\main\AndroidManifest.xml
│   │   └── gradle\wrapper\gradle-wrapper.properties
│   └── test\
│       └── widget_test.dart
│
└── tests_e2e\                          # Independent E2E Test Suite (Tiers 1-4)
    ├── test_runner.py
    ├── tier1_feature_coverage.py
    ├── tier2_boundary_corner.py
    ├── tier3_cross_feature_combinations.py
    └── tier4_real_world_scenarios.py
```

## Interface Contracts

### 1. Leaf Disease Diagnosis: `/api/v1/leaf/diagnose`
- **Method**: `POST`
- **Content-Type**: `multipart/form-data`
- **Request Parameters**:
  - `file`: `UploadFile` (JPEG/PNG leaf image)
  - `crop`: `str` (Enum: `Guava`, `Papaya`, `Brinjal`, `Cumin`, `Castor`)
- **Response** (`200 OK`):
  ```json
  {
    "crop": "Guava",
    "condition_detected": "Guava_anthrecnose",
    "normalized_disease": "Anthracnose",
    "condition_type": "Biotic",
    "confidence_pct": 98.42,
    "confidence_alert": false,
    "gradcam_available": true,
    "gradcam_base64": "data:image/png;base64,iVBORw0KGgo...",
    "image_id": "img_20261102_073000_123456.jpg",
    "status": "success"
  }
  ```

### 2. Soil Health Assessment: `/api/v1/soil/assess`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **Request Body**:
  ```json
  {
    "crop": "Cumin",
    "Nitrogen": 120.0,
    "Phosphorus": 25.0,
    "Potassium": 180.0,
    "pH": 7.4,
    "Conductivity": 1400.0,
    "Copper": null,
    "Ferrous": null,
    "Manganese": null,
    "Sulphur": null,
    "Zinc": null
  }
  ```
  *(Missing sensor parameters automatically imputed with empirical medians)*
- **Response** (`200 OK`):
  ```json
  {
    "crop": "Cumin",
    "soil_status": "Healthy",
    "health_probability": 0.884,
    "salinity_cliff_alert": false,
    "deficiencies": ["Nitrogen"],
    "toxicities": [],
    "status": "success"
  }
  ```

### 3. Precision Fertilizer Recommendation: `/api/v1/fertilizer/recommend`
- **Method**: `POST`
- **Content-Type**: `application/json`
- **Request Body**:
  ```json
  {
    "crop": "Brinjal",
    "condition_type": "Abiotic",
    "affected_parameter": "Phosphorus",
    "parameter_level": "Low"
  }
  ```
- **Response** (`200 OK`):
  ```json
  {
    "crop": "Brinjal",
    "intervention_class_id": 5,
    "intervention_class_name": "Phosphatic_Fertilizer (SSP/DAP)",
    "recommended_fertilizer": "Single Super Phosphate (SSP) or DAP",
    "dosage": "150-200 kg/ha basal application",
    "farmer_advisory": "Apply Single Super Phosphate at basal stage. Recheck soil P after 45 days.",
    "status": "success"
  }
  ```

### 4. Unified Multimodal Assessment: `/api/v1/unified/assess`
- **Method**: `POST`
- **Content-Type**: `multipart/form-data`
- **Parameters**:
  - `file`: `UploadFile` (leaf image, optional if soil only)
  - `crop`: `str` (Guava, Papaya, Brinjal, Cumin, Castor)
  - `soil_data`: `str` (JSON string of soil parameters)
- **Response** (`200 OK`):
  ```json
  {
    "assessment_id": "diag_20261102_073000_uuid",
    "timestamp": "2026-11-02T07:30:00Z",
    "crop": "Guava",
    "leaf_diagnosis": {
      "detected_condition": "Guava_anthrecnose",
      "normalized_disease": "Anthracnose",
      "condition_type": "Biotic",
      "confidence_pct": 97.5,
      "gradcam_base64": "data:image/png;base64,..."
    },
    "soil_health": {
      "status": "Healthy",
      "probability": 0.82
    },
    "integrated_decision": {
      "pipeline_stage_flags": {
        "sample_pairing_verified": true,
        "crop_mismatch_detected": false,
        "low_confidence_alert": false,
        "conflict_detected": false,
        "conflict_type": null
      },
      "primary_cause": "Biotic Pathogen Infection (Anthracnose)",
      "fertilizer_suppressed": true,
      "suppression_reason": "BIOTIC_PATHOGEN_ACTIVE: Chemical fertilizers are strictly withheld during active fungal/bacterial infection to prevent pathogen vigor acceleration.",
      "prescriptions": [
        {
          "type": "Chemical_Fungicide",
          "product": "Copper Oxychloride or Mancozeb",
          "dosage": "3 gm / Litre water",
          "advisory": "Prune infected branches and burn them; spray before monsoon."
        }
      ]
    },
    "status": "success"
  }
  ```

### 5. Local SQLite Persistence Schema
```sql
CREATE TABLE IF NOT EXISTS diagnostic_records (
    id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    crop TEXT NOT NULL,
    leaf_condition TEXT,
    condition_type TEXT,
    confidence REAL,
    soil_status TEXT,
    soil_probability REAL,
    primary_cause TEXT,
    fertilizer_suppressed INTEGER,
    prescriptions_json TEXT,
    image_path TEXT,
    report_path TEXT
);
```
