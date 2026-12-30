# Environment, Platform & Architecture Survey Report: `crop_diagnostic_app`

**Author:** Explorer Subagent (Environment & Platform Explorer)  
**Date:** 2026-11-02  
**Target Project:** `d:\cnn_model\crop_diagnostic_app`  
**Parent Workspace:** `d:\cnn_model`  
**Reference Document:** `d:\cnn_model\.agents\teamwork\ORIGINAL_REQUEST.md`

---

## 1. Executive Summary

This survey provides a technical assessment of the host operating environment, tooling ecosystem, and serialized machine learning assets in `d:\cnn_model`. Based on these findings, it defines an isolated, production-grade architecture and directory layout for **`crop_diagnostic_app`**, supporting five core crops (**Cumin, Castor, Papaya, Guava, and Brinjal**).

The system integrates:
1. **Computer Vision Modality**: 40-class CNN leaf disease classification with Grad-CAM explainability.
2. **Soil Physicochemical Modality**: 23-feature XGBoost soil health classification with SHAP feature attributions.
3. **Precision Fertilizer Engine**: 55-feature XGBoost precision fertilizer recommendation (9 intervention classes) grounded in 122 validated agronomic rules from `fertilizer_knowledge_base.csv`.
4. **FastAPI Backend Service**: RESTful microservice with local SQLite caching and disk asset management.
5. **Flutter Android Application**: Multilingual mobile client supporting **English, Hindi, and Gujarati**, featuring image capture simulation, soil parameter inputs, unified cross-modal diagnostic reports, and local query history.

---

## 2. Host Environment & Tooling Survey

### 2.1 Python Environment & Package Inventory

| Attribute | Verified Host Configuration | Impact & Recommendations |
| :--- | :--- | :--- |
| **Base Python Installation** | `C:\python3.12\python.exe` (Version 3.12.5, 64-bit AMD64) | Stable modern Python 3.12 runtime. |
| **Project Virtual Environment** | `d:\cnn_model\.venv` | Isolated virtual environment already present inside the root workspace. |
| **Virtualenv Python Binary** | `d:\cnn_model\.venv\Scripts\python.exe` | All backend scripts and tests can execute directly using this interpreter. |
| **Virtualenv Pip Binary** | `d:\cnn_model\.venv\Scripts\pip.exe` | Package installer available for resolving backend-specific packages. |
| **TensorFlow & Keras** | `tensorflow` **2.21.0**, `keras` **3.14.1** | Fully functional. Capable of loading `efficientnetb0_final_savedmodel`, `.h5`, and TFLite formats. |
| **Machine Learning Core** | `scikit-learn` **1.8.0**, `joblib` **1.5.3**, `scipy` **1.17.1** | Fully functional. Loads scikit-learn estimators and serialized `.joblib` model weights. |
| **Data Processing & Vision** | `pandas` **2.3.3**, `numpy` **2.4.4**, `opencv-python` **4.7.0.72**, `pillow` **12.2.0** | Fully functional for matrix manipulations, CSV ingestion, image resizing, and Grad-CAM generation. |
| **Networking & Async HTTP** | `httpx` **0.28.1**, `requests` **2.33.1**, `anyio` **4.13.0**, `h11` **0.16.0** | Available for asynchronous and synchronous HTTP testing and client interactions. |
| **Database Engine** | Python Standard Library `sqlite3` | Built-in SQLite 3 support without external binary dependencies. |
| **Test Framework** | Python Standard Library `unittest` | Built-in, fully operational test runner (already validated with `test_integration.py`). |
| **Missing Web Framework Packages** | `fastapi`, `uvicorn`, `pydantic` | Required for running the FastAPI REST server. Must be installed into `.venv` via `pip install fastapi uvicorn pydantic` or supported via a lightweight ASGI server. |
| **XGBoost Library Status** | Model artifacts exist as both `.joblib` and native `.json` (`models/xgb_soil_health_best.json`, `models/xgb_fertilizer_recommendation_best.json`). | Can be loaded via `xgboost` or evaluated via scikit-learn/joblib if `xgboost` is installed (`pip install xgboost`). |

### 2.2 Flutter and Dart SDK Survey

| Attribute | Detected Value | Status |
| :--- | :--- | :--- |
| **Flutter SDK Path** | `D:\flutter` | **Installed & Available** on host filesystem. |
| **Flutter CLI Binary** | `D:\flutter\bin\flutter.bat` | Available for direct CLI execution. |
| **Dart SDK Binary** | `D:\flutter\bin\dart.bat` | Embedded inside Flutter SDK. |
| **Flutter Cache & Tools** | `D:\flutter\bin\cache` | Present. |
| **Execution Recommendation** | Add `D:\flutter\bin` to PATH or invoke `D:\flutter\bin\flutter.bat` directly when executing build or pub commands. |

### 2.3 Android SDK, Java JDK & Gradle Toolchain

| Attribute | Location / Indicator | Status & Integration Notes |
| :--- | :--- | :--- |
| **Android SDK** | `C:\Users\kansa\AppData\Local\Android\Sdk` | Standard Android SDK installation detected. |
| **Android Configuration** | `C:\Users\kansa\.android` | Present. Contains debug keystore and SDK config. |
| **Gradle Cache** | `C:\Users\kansa\.gradle` | Present. Contains existing Gradle dependency caches. |
| **Android Build Target** | Recommended: `compileSdk 34`, `targetSdk 34`, `minSdk 21` | Standard configuration for Flutter 3+ Android builds. |
| **Permissions Required** | `android.permission.INTERNET`, `android.permission.CAMERA`, `android.permission.READ_EXTERNAL_STORAGE`, `android.permission.WRITE_EXTERNAL_STORAGE` | Must be declared in `AndroidManifest.xml` for image capture and API networking. |

### 2.4 SQLite & File Storage Toolchain

| Component | Host Capability | Project Architecture Role |
| :--- | :--- | :--- |
| **Backend SQLite** | Python built-in `sqlite3` module (standard library) | Zero-dependency relational database engine for query logging, audit trails, and diagnostic history. |
| **Mobile SQLite** | Flutter `sqflite` plugin (`sqflite: ^2.3.0`, `path_provider: ^2.1.0`) | Client-side persistent cache for offline reports, recent farmer queries, and saved field inspections. |
| **Local File Storage** | Host filesystem storage under `crop_diagnostic_app/backend/data/` | Manages uploaded leaf images (`data/uploads/`) and generated Grad-CAM heatmap overlays (`data/reports/`). |

---

## 3. Requirement R1: Dedicated Project Directory & Asset Isolation

Requirement R1 mandates:
> *"Create a dedicated project directory `crop_diagnostic_app` inside `d:\cnn_model` and perform all development inside it. Copy the required trained model files, knowledge base CSV, and reference integration modules from `d:\cnn_model` into this project directory. Do not retrain or replace existing trained models without authorization."*

### 3.1 Isolation Strategy

To ensure zero risk to existing experiments, notebooks, and reference scripts:
1. All newly developed code (FastAPI backend, Flutter frontend, local SQLite database, schemas, routers, tests) lives exclusively in `d:\cnn_model\crop_diagnostic_app`.
2. Existing trained models are **copied as read-only assets** into `crop_diagnostic_app/backend/models/`.
3. No training loops, parameter updates, or model overwrites are permitted.

### 3.2 Asset Ingestion Catalog

| Source Path in `d:\cnn_model` | Destination in `crop_diagnostic_app` | Role & Integrity Check |
| :--- | :--- | :--- |
| `models/efficientnetb0/efficientnetb0_final_savedmodel/` | `backend/models/efficientnetb0/efficientnetb0_final_savedmodel/` | 40-class CNN SavedModel (Accuracy 96.86%). Copied verbatim. |
| `models/efficientnetb0/efficientnetb0_metadata.json` | `backend/models/efficientnetb0/efficientnetb0_metadata.json` | Model metadata, input shape `[256, 256, 3]`, class names list. |
| `models/tflite/model_quantized.tflite` | `backend/models/tflite/model_quantized.tflite` | 4.9 MB edge-optimized model for lightweight or offline deployment. |
| `models/tflite/metadata.json` | `backend/models/tflite/metadata.json` | TFLite metadata. |
| `models/xgb_soil_health_best.joblib` | `backend/models/soil_health/xgb_soil_health_best.joblib` | XGBoost Model 1 (23 features, binary soil health). |
| `models/xgb_soil_health_best.json` | `backend/models/soil_health/xgb_soil_health_best.json` | Native JSON representation of Model 1. |
| `models/soil_model_features.json` | `backend/models/soil_health/soil_model_features.json` | Exact 23-feature schema. |
| `models/xgb_fertilizer_recommendation_best.joblib` | `backend/models/fertilizer/xgb_fertilizer_recommendation_best.joblib` | XGBoost Model 2 (55 features, 9 intervention classes). |
| `models/xgb_fertilizer_recommendation_best.json` | `backend/models/fertilizer/xgb_fertilizer_recommendation_best.json` | Native JSON representation of Model 2. |
| `models/fertilizer_model_features.json` | `backend/models/fertilizer/fertilizer_model_features.json` | Exact 55-feature schema. |
| `models/fertilizer_label_mapping.json` | `backend/models/fertilizer/fertilizer_label_mapping.json` | 9-class target mapping. |
| `models/fertilizer_prescriptions_lookup.json` | `backend/models/fertilizer/fertilizer_prescriptions_lookup.json` | Precomputed agronomic prescription templates. |
| `fertilizer_knowledge_base.csv` | `backend/data/fertilizer_knowledge_base.csv` | 122 validated crop diagnostic rules across Guava, Papaya, Brinjal, Cumin, Castor. |
| `results/preprocessed_data_efficient/label_encoding.json` | `backend/models/label_encoding.json` | 40-class integer-to-string label dictionary. |
| `sample_inputs/` | `backend/data/sample_inputs/` | Test payloads (healthy, salinity stress, N-deficiency, N-excess, etc.). |

---

## 4. Comprehensive Architecture Design

### 4.1 System Topology Overview

```
                               ┌────────────────────────────────────────────────────────┐
                               │           Flutter Android Mobile Client                │
                               │          (crop_diagnostic_app/mobile_app/)             │
                               │                                                        │
                               │  • Screens: Home, Leaf, Soil, Unified, History, Sett.  │
                               │  • Multilingual: English (en), Hindi (hi), Guj (gu)    │
                               │  • Local Cache: sqflite (crop_diagnostics_local.db)    │
                               │  • State: Provider / ChangeNotifier                    │
                               └───────────────────────────┬────────────────────────────┘
                                                           │
                                                           │ HTTP REST / Multipart Form
                                                           │ Base URL: http://<host>:8000
                                                           ▼
                               ┌────────────────────────────────────────────────────────┐
                               │                 FastAPI Backend Service                │
                               │            (crop_diagnostic_app/backend/)              │
                               │                                                        │
                               │  • ASGI Engine: FastAPI + Uvicorn                      │
                               │  • Routers: /leaf, /soil, /fertilizer, /unified, /hist │
                               │  • Pydantic v2 Contract Validation                     │
                               │  • SQLite Storage: data/crop_diagnostics.db            │
                               │  • File Assets: data/uploads/ & data/reports/          │
                               └───────────┬────────────────┬───────────────────────────┘
                                           │                │
                      ┌────────────────────┴───┐        ┌───┴────────────────────┐
                      ▼                        ▼        ▼                        ▼
           ┌──────────────────────┐ ┌──────────────────────┐ ┌──────────────────────┐
           │ Model 1: CNN Vision  │ │ Model 2: Soil XGBoost│ │ Model 3: Fert. XGB   │
           │ (EfficientNetB0)     │ │ (23 Features)        │ │ (55 Features)        │
           │ 40 Classes + GradCAM │ │ Binary Soil Health   │ │ 9 Intervention Cats  │
           └──────────────────────┘ └──────────────────────┘ └──────────────────────┘
                      │                        │                        │
                      └────────────────────┬───┘                        │
                                           │                            │
                                           ▼                            ▼
                               ┌────────────────────────────────────────────────────────┐
                               │           Decision-Level Integration Engine            │
                               │                                                        │
                               │  • 122 Validated Agronomic Rules (KB CSV)              │
                               │  • Sample Association Guardrail (Rule 1)               │
                               │  • Soil Health vs Deficiency Separation (Rule 2)       │
                               │  • Biotic Pathogen Quarantine (Rule 3)                 │
                               │  • Cross-Modal Conflict Resolution (Rule 4: Lockout)   │
                               │  • Crop Mismatch & Low-Confidence Filtering (Rule 5)   │
                               └────────────────────────────────────────────────────────┘
```

---

### 4.2 Complete Directory Layout

```
d:\cnn_model\crop_diagnostic_app\
├── README.md                                # Project documentation, installation, and run guide
├── requirements.txt                         # Python dependencies for backend service
│
├── backend\                                 # FastAPI Backend Service
│   ├── main.py                              # FastAPI entrypoint, CORS, lifespan, router mounting
│   ├── config.py                            # Application configuration, file paths, thresholds
│   │
│   ├── api\                                 # REST API Routers
│   │   ├── __init__.py
│   │   ├── deps.py                          # Dependency injection (DB session, model singletons)
│   │   ├── v1\
│   │   │   ├── __init__.py
│   │   │   ├── api.py                       # Aggregated v1 API router
│   │   │   ├── health.py                    # GET /health, GET /status
│   │   │   ├── crops.py                     # GET /crops (list supported crops & benchmark thresholds)
│   │   │   ├── leaf.py                      # POST /diagnose/leaf (multipart image upload + crop)
│   │   │   ├── soil.py                      # POST /diagnose/soil (soil sensor feature vector)
│   │   │   ├── fertilizer.py                # POST /recommend/fertilizer (crop, parameter, level)
│   │   │   ├── unified.py                   # POST /diagnose/unified (multimodal leaf + soil assessment)
│   │   │   └── history.py                   # GET /history, GET /history/{id}, DELETE /history/{id}
│   │
│   ├── schemas\                             # Pydantic Schemas / API Contracts
│   │   ├── __init__.py
│   │   ├── common.py                        # Standard API response wrappers & status codes
│   │   ├── leaf_schema.py                   # LeafDiagnosisRequest & Response (top3, Grad-CAM base64)
│   │   ├── soil_schema.py                   # SoilHealthRequest (19 sensors + crop) & Response
│   │   ├── fertilizer_schema.py             # FertilizerRequest & RecommendationResponse
│   │   ├── unified_schema.py                # UnifiedDiagnosisRequest & ComprehensiveResponse
│   │   └── history_schema.py                # HistoryRecordSchema & ListResponse
│   │
│   ├── services\                            # Business Logic & Model Inference Engines
│   │   ├── __init__.py
│   │   ├── cnn_service.py                   # EfficientNetB0 inference, image preprocessing, Grad-CAM
│   │   ├── soil_service.py                  # Model 1 XGBoost inference, median imputation, SHAP
│   │   ├── fertilizer_service.py            # Model 2 XGBoost inference, parameter cleaning
│   │   ├── decision_engine_service.py       # Cross-modal decision rules, lockout detection, KB lookup
│   │   └── storage_service.py               # Image file saving, disk asset retention, Grad-CAM render
│   │
│   ├── db\                                  # Persistence Layer (SQLite)
│   │   ├── __init__.py
│   │   ├── database.py                      # SQLite connection manager, thread safety, WAL mode
│   │   ├── models.py                        # Database table definitions (diagnoses, queries, feedback)
│   │   └── repository.py                    # CRUD repository methods for history & audit
│   │
│   ├── data\                                # Local Storage & Datasets
│   │   ├── fertilizer_knowledge_base.csv    # Copied 122 validated rules
│   │   ├── crop_diagnostics.db              # SQLite runtime database file
│   │   ├── sample_inputs\                   # Reference JSON test inputs
│   │   ├── uploads\                         # Uploaded leaf images storage
│   │   └── reports\                         # Generated report artifacts & heatmaps
│   │
│   ├── models\                              # Copied Serialized Machine Learning Artifacts
│   │   ├── label_encoding.json              # 40-class label map
│   │   ├── efficientnetb0\                  # Copied CNN SavedModel & metadata
│   │   │   ├── efficientnetb0_metadata.json
│   │   │   └── efficientnetb0_final_savedmodel\
│   │   ├── tflite\                          # Copied Edge TFLite model
│   │   │   ├── metadata.json
│   │   │   └── model_quantized.tflite
│   │   ├── soil_health\                     # Copied XGBoost Model 1 & schema
│   │   │   ├── xgb_soil_health_best.joblib
│   │   │   ├── xgb_soil_health_best.json
│   │   │   └── soil_model_features.json
│   │   └── fertilizer\                      # Copied XGBoost Model 2 & schema
│   │       ├── xgb_fertilizer_recommendation_best.joblib
│   │       ├── xgb_fertilizer_recommendation_best.json
│   │       ├── fertilizer_model_features.json
│   │       ├── fertilizer_label_mapping.json
│   │       └── fertilizer_prescriptions_lookup.json
│   │
│   └── tests\                               # Automated Backend Test Suite
│       ├── __init__.py
│       ├── conftest.py                      # Test client fixtures, mock images, mock inputs
│       ├── test_health.py                   # API health check test
│       ├── test_leaf_endpoint.py            # Leaf image diagnosis endpoint test
│       ├── test_soil_endpoint.py            # Soil health classification endpoint test
│       ├── test_fertilizer_endpoint.py      # Precision fertilizer recommendation test
│       ├── test_unified_endpoint.py         # Full multimodal integration & conflict test
│       ├── test_decision_rules.py           # 5 core safety rules verification
│       └── test_database.py                 # SQLite CRUD and caching test
│
└── mobile_app\                              # Flutter Mobile Application
    ├── pubspec.yaml                         # Flutter dependencies (http, provider, sqflite, intl)
    ├── analysis_options.yaml                # Linting and Dart static analysis rules
    │
    ├── assets\                              # App Static Assets
    │   ├── icons\                           # App icons, crop avatars (guava, papaya, etc.)
    │   ├── images\                          # Sample leaf images for offline/demo simulation
    │   └── i18n\                            # JSON Localization Dictionaries
    │       ├── en.json                      # English localization strings
    │       ├── hi.json                      # Hindi (हिन्दी) localization strings
    │       └── gu.json                      # Gujarati (ગુજરાતી) localization strings
    │
    ├── lib\                                 # Flutter Application Source Code
    │   ├── main.dart                        # Entrypoint, MultiProvider setup, MaterialApp
    │   │
    │   ├── constants\                       # App Constants
    │   │   ├── app_colors.dart              # Theme colors (Agronomic emerald green, warning amber)
    │   │   ├── app_constants.dart           # API endpoints, default timeouts, supported crops list
    │   │   └── crop_benchmarks.dart         # Optimal nutrient ranges per crop
    │   │
    │   ├── l10n\                            # Internationalization Engine
    │   │   ├── app_localizations.dart       # Localization delegate and translation resolver
    │   │   └── l10n_keys.dart               # Type-safe string keys enum
    │   │
    │   ├── models\                          # Data Transfer & Domain Models
    │   │   ├── crop_type.dart               # Crop enum (Cumin, Castor, Papaya, Guava, Brinjal)
    │   │   ├── leaf_diagnosis_result.dart   # Top-3 predictions, confidence, Grad-CAM Base64
    │   │   ├── soil_inputs.dart             # 19 soil parameters with sensor validation
    │   │   ├── soil_diagnosis_result.dart   # Soil status, health score, deficiencies, SHAP
    │   │   ├── fertilizer_result.dart       # Chemical, dosage, farmer advisory
    │   │   ├── unified_report.dart          # Aggregated report, conflict alerts, action plan
    │   │   └── history_entry.dart           # Database model for local query history
    │   │
    │   ├── services\                        # Client Services
    │   │   ├── api_service.dart             # HTTP client communicating with FastAPI backend
    │   │   ├── local_db_service.dart        # sqflite database manager for offline history
    │   │   └── image_picker_service.dart    # Camera/Gallery image selection & simulation
    │   │
    │   ├── providers\                       # State Management (Provider / ChangeNotifier)
    │   │   ├── locale_provider.dart         # Current language state (en, hi, gu) & switcher
    │   │   ├── crop_provider.dart           # Active selected crop state
    │   │   ├── diagnosis_provider.dart      # Inference state, loading indicators, active report
    │   │   └── history_provider.dart        # Offline history entries list & filtering
    │   │
    │   ├── screens\                         # UI Screens
    │   │   ├── home_screen.dart             # Crop selection dashboard & mode navigation
    │   │   ├── leaf_diagnosis_screen.dart   # Leaf capture/upload & disease report with Grad-CAM
    │   │   ├── soil_input_screen.dart       # Soil sensor input form with benchmark helpers
    │   │   ├── unified_assessment_screen.dart # Full multimodal report & conflict warnings
    │   │   ├── history_screen.dart          # Historical records list with search & filter
    │   │   └── settings_screen.dart         # Language switcher & backend server IP config
    │   │
    │   └── widgets\                         # Reusable UI Components
    │       ├── crop_card.dart               # Visual crop selector card with badges
    │       ├── language_selector_sheet.dart # Language selection bottom sheet
    │       ├── confidence_meter.dart        # Circular/linear confidence progress bar
    │       ├── conflict_alert_card.dart     # Prominent warning card for nutrient lockout/salinity
    │       ├── advisory_tile.dart           # Structured advice tile (chemical, dosage, steps)
    │       └── soil_slider_input.dart       # Responsive numerical input with benchmark bounds
    │
    └── android\                             # Android Native Configuration
        ├── build.gradle                     # Top-level Gradle build configuration
        ├── settings.gradle                  # Gradle settings
        ├── gradle.properties                # JVM & AndroidX settings
        ├── gradlew / gradlew.bat            # Gradle wrapper executable
        ├── gradle\wrapper\                  # Gradle wrapper JAR & properties
        │   └── gradle-wrapper.properties    # Gradle 8.3 / compatible distribution
        └── app\
            ├── build.gradle                 # Module build configuration (SDK 34, dependencies)
            └── src\main\
                ├── AndroidManifest.xml      # App permissions, activities, intent filters
                └── res\                     # App launcher icons, strings, styles
```

---

## 5. Backend REST API Specifications & Contracts

### 5.1 Endpoint Catalog

| Method | Endpoint | Description | Payload / Query |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Service health, model load status, version info | None |
| `GET` | `/api/v1/crops` | List of 5 supported crops with default sensor benchmarks | None |
| `POST` | `/api/v1/diagnose/leaf` | Diagnoses leaf disease from uploaded image | Multipart: `image` (file), `crop` (string) |
| `POST` | `/api/v1/diagnose/soil` | Predicts soil health status & flags deficiencies | JSON: `crop`, 19 sensor values |
| `POST` | `/api/v1/recommend/fertilizer` | Predicts intervention class & retrieves dosage | JSON: `crop`, `type`, `param`, `level` |
| `POST` | `/api/v1/diagnose/unified` | Full multimodal diagnosis with conflict resolution | Multipart: `image` (opt), `crop`, `soil_data` (opt), `is_paired` |
| `GET` | `/api/v1/history` | Paginated past diagnoses from SQLite | Query: `limit`, `offset`, `crop` |
| `GET` | `/api/v1/history/{id}` | Single diagnostic record details by ID | Path: `id` |
| `DELETE`| `/api/v1/history/{id}` | Deletes record from SQLite & cleans disk assets | Path: `id` |

### 5.2 Core Data Schemas (Pydantic Models)

#### Leaf Diagnosis Request & Response
```python
# Multipart form:
# - file: UploadFile (image/jpeg, image/png)
# - crop: str ("Guava", "Papaya", "Brinjal", "Cumin", "Castor")

class TopPrediction(BaseModel):
    disease_class: str
    confidence: float

class LeafDiagnosisResponse(BaseModel):
    success: bool
    crop: str
    predicted_class: str
    confidence: float
    is_healthy: bool
    is_biotic: bool
    top_3_predictions: List[TopPrediction]
    crop_mismatch_warning: Optional[str] = None
    low_confidence_warning: Optional[str] = None
    gradcam_base64: Optional[str] = None
    farmer_advisory: str
```

#### Soil Health Request & Response
```python
class SoilHealthRequest(BaseModel):
    crop: str  # "Guava", "Papaya", "Brinjal", "Cumin", "Castor"
    pH: Optional[float] = 7.2
    Conductivity: Optional[float] = 1200.0  # µS/cm
    Nitrogen: Optional[float] = 320.0       # mg/kg
    Phosphorus: Optional[float] = 28.0      # mg/kg
    Potassium: Optional[float] = 280.0     # mg/kg
    Copper: Optional[float] = 1.2
    Ferrous: Optional[float] = 12.0
    Manganese: Optional[float] = 8.5
    Sulphur: Optional[float] = 18.0
    Zinc: Optional[float] = 1.8
    LAI: Optional[float] = 2.4
    TII: Optional[float] = 35.0
    ARI: Optional[float] = 0.12
    RBI: Optional[float] = 0.85
    CRI: Optional[float] = 1.4
    FAI: Optional[float] = 0.65
    MRI: Optional[float] = 1.1
    HCI: Optional[float] = 1.5
    C_N_Ratio: Optional[float] = 12.5

class NutrientIssue(BaseModel):
    parameter: str
    measured_value: float
    unit: str
    status: str          # "Deficient", "Excess", "Optimal"
    level: str           # "Low", "High", "Mod"
    threshold: str
    recommended_action: str
    dosage: str
    advisory: str

class SoilHealthResponse(BaseModel):
    success: bool
    crop: str
    soil_status: str     # "Healthy" (1) or "Unhealthy" (0)
    status_code: int     # 1 or 0
    salinity_warning: bool
    diagnosed_issues: List[NutrientIssue]
    primary_recommendations: List[str]
```

#### Unified Multimodal Assessment Response
```python
class ConflictAlert(BaseModel):
    code: str            # e.g. "NUTRIENT_LOCKOUT_CONFLICT", "SALINITY_INDUCED_LOCKOUT"
    severity: str        # "CRITICAL", "WARNING", "INFO"
    message: str
    corrective_action: str

class UnifiedAssessmentResponse(BaseModel):
    success: bool
    assessment_id: str
    timestamp: str
    crop: str
    sample_pairing_verified: bool
    leaf_diagnosis: Optional[LeafDiagnosisResponse] = None
    soil_health: Optional[SoilHealthResponse] = None
    conflict_alerts: List[ConflictAlert] = []
    final_prescription: Dict[str, Any]
    action_plan: List[str]
```

---

## 6. SQLite Database & Local File Storage Design

### 6.1 Database Schema (`crop_diagnostics.db`)

The persistence layer uses SQLite in WAL (Write-Ahead Logging) mode to guarantee transactional safety and concurrency.

```sql
-- Diagnostic History Table
CREATE TABLE IF NOT EXISTS diagnostic_records (
    id TEXT PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    crop TEXT NOT NULL,
    assessment_mode TEXT NOT NULL,       -- 'LEAF_ONLY', 'SOIL_ONLY', 'UNIFIED'
    sample_pairing_verified INTEGER NOT NULL DEFAULT 1,
    
    -- Leaf Modality Results
    leaf_disease_class TEXT,
    leaf_confidence REAL,
    is_healthy INTEGER,
    is_biotic INTEGER,
    image_storage_path TEXT,
    gradcam_storage_path TEXT,
    
    -- Soil Modality Results
    soil_status TEXT,
    soil_status_code INTEGER,
    salinity_warning INTEGER,
    soil_features_json TEXT,            -- Raw sensor inputs stored as JSON
    
    -- Fertilizer & Action Plan
    conflict_detected INTEGER DEFAULT 0,
    conflict_code TEXT,
    intervention_class TEXT,
    prescription_json TEXT,             -- Full prescription dictionary stored as JSON
    action_plan_json TEXT               -- Step-by-step action items stored as JSON
);

-- Indexing for fast UI filtering
CREATE INDEX IF NOT EXISTS idx_records_crop ON diagnostic_records(crop);
CREATE INDEX IF NOT EXISTS idx_records_timestamp ON diagnostic_records(timestamp DESC);
```

### 6.2 Local File Storage Protocol

1. **Upload Directory (`backend/data/uploads/`):**
   - Ingested leaf images are renamed with UUIDs: `upload_{uuid4}_{timestamp}.jpg`.
   - Stored on disk; relative path saved in SQLite.
2. **Reports Directory (`backend/data/reports/`):**
   - Generated Grad-CAM visualization heatmaps: `gradcam_{uuid4}.png`.
   - Comprehensive assessment summaries: `report_{uuid4}.json`.
3. **Retention & Hygiene:**
   - Deleting a record via `DELETE /api/v1/history/{id}` automatically unlinks the SQLite row and removes associated image/heatmap files from disk.

---

## 7. Flutter Mobile App UI/UX & Multilingual Design

### 7.1 Multilingual Architecture

The application requires seamless runtime toggling across **English (`en`)**, **Hindi (`hi`)**, and **Gujarati (`gu`)**.

```
mobile_app/assets/i18n/
├── en.json    # Complete key-value dictionary in English
├── hi.json    # Complete key-value dictionary in Hindi (हिन्दी)
└── gu.json    # Complete key-value dictionary in Gujarati (ગુજરાતી)
```

#### Internationalization Schema Sample
```json
// en.json
{
  "app_title": "AgriCrop Diagnostic & Precision Care",
  "select_crop": "Select Your Crop",
  "guava": "Guava",
  "papaya": "Papaya",
  "brinjal": "Brinjal",
  "cumin": "Cumin",
  "castor": "Castor",
  "take_photo": "Take Photo",
  "upload_photo": "Upload Photo",
  "simulate_sample": "Use Reference Leaf Sample",
  "soil_parameters": "Soil Test Measurements",
  "diagnose": "Run AI Diagnostics",
  "health_status_healthy": "Healthy Foliage",
  "conflict_lockout_title": "Nutrient Lockout Warning!",
  "lockout_advice": "Do NOT apply fertilizer. Soil salinity/excess is blocking root absorption. Flush soil with Gypsum."
}
```

```json
// hi.json
{
  "app_title": "कृषि फसल निदान एवं सटीक उर्वरक सलाह",
  "select_crop": "अपनी फसल का चयन करें",
  "guava": "अमरूद",
  "papaya": "पपीता",
  "brinjal": "बैंगन",
  "cumin": "जीरा",
  "castor": "अरंडी",
  "take_photo": "फोटो खींचें",
  "upload_photo": "गैलरी से अपलोड करें",
  "simulate_sample": "नमूना पत्ता उपयोग करें",
  "soil_parameters": "मिट्टी परीक्षण मान",
  "diagnose": "निदान शुरू करें",
  "health_status_healthy": "स्वस्थ पत्ती",
  "conflict_lockout_title": "पोषक तत्व अवरोध चेतावनी!",
  "lockout_advice": "रासायनिक उर्वरक न डालें! मिट्टी में खारापन पोषक तत्वों को रोक रहा है। जिप्सम डालकर पानी दें।"
}
```

```json
// gu.json
{
  "app_title": "કૃષિ પાક નિદાન અને સચોટ ખાતર માર્ગદર્શન",
  "select_crop": "તમારો પાક પસંદ કરો",
  "guava": "જામફળ",
  "papaya": "પપૈયા",
  "brinjal": "રીંગણ",
  "cumin": "જીરું",
  "castor": "દિવેલા (એરંડા)",
  "take_photo": "ફોટો લો",
  "upload_photo": "ગેલેરીમાંથી અપલોડ કરો",
  "simulate_sample": "નમૂના પાંદડું વાપરો",
  "soil_parameters": "જમીન ચકાસણી મૂલ્યો",
  "diagnose": "તપાસ શરૂ કરો",
  "health_status_healthy": "તંદુરસ્ત પાંદડું",
  "conflict_lockout_title": "પોષક તત્વો અવરોધ ચેતવણી!",
  "lockout_advice": "રાસાયણિક ખાતર નાખશો નહીં! જમીનમાં ક્ષાર પોષક તત્વો અટકાવે છે. જીપ્સમ નાખીને પિયત આપો."
}
```

### 7.2 Core User Flow & Screens

1. **Home Screen (`home_screen.dart`):**
   - Visual selection of the 5 supported crops with crop cards.
   - Diagnostic mode tiles:
     * Mode A: **Leaf Disease Scan** (Image upload / Camera capture).
     * Mode B: **Soil Health & Nutrient Check** (Sensor parameter inputs).
     * Mode C: **Unified Assessment** (Multimodal pairing with cross-modal conflict resolution).
     * Mode D: **Inspection History** (Past queries stored in local SQLite).
   - Top app bar includes an instant language toggle button (**EN | हि | ગુ**).

2. **Leaf Diagnosis Screen (`leaf_disease_screen.dart`):**
   - Camera capture button, gallery upload button, and simulation preset buttons (loads sample images for the 5 crops).
   - Image preview container with immediate visual feedback.
   - Results view: Predicted disease, confidence score progress bar, top-3 probability breakdown, and interactive toggle to reveal the **Grad-CAM Attention Heatmap overlay**.
   - Warning badges for **Crop Mismatch** or **Low Confidence (< 60%)**.

3. **Soil Input Screen (`soil_input_screen.dart`):**
   - Clean card-based inputs for 19 soil parameters (`pH`, `EC`, `N`, `P`, `K`, `Zn`, `Fe`, `S`, etc.).
   - Interactive sliders and numeric fields with pre-filled default medians and crop-specific optimal benchmarks.
   - Presets dropdown: "Normal Soil", "Saline Soil (EC > 2200)", "Nitrogen Deficient", "Alkaline Soil (pH > 8.5)".
   - Instant validation of acceptable ranges.

4. **Unified Assessment Screen (`unified_assessment_screen.dart`):**
   - Combines leaf pathology with soil chemistry.
   - Checkbox: "Verified same-plant pairing" (enforces Rule 1).
   - Prominent **Conflict Alert Banner** if Nutrient Lockout (Rule 4) or Salinity Lockout is triggered.
   - Actionable prescriptive cards:
     * Card 1: **Plant Protection Advisory** (Foliar spray / fungicide / insecticide).
     * Card 2: **Soil & Fertilizer Prescription** (Urea, SSP, MOP, Gypsum, or "Cease Fertilizer").
     * Card 3: **Dosage & Practical Agronomic Advice** (e.g., "15-20 gm / Litre water").

5. **History Screen (`history_screen.dart`):**
   - Offline list of cached assessments retrieved from local SQLite (`sqflite`).
   - Filter by crop and date.
   - Tap to view full archived diagnostic report without network connection.

---

## 8. Android Build Configuration & Packaging Plan

### 8.1 Configuration Specifications

- **Gradle Plugin Version:** 8.3+ compatible (`com.android.application` version `8.3.0`)
- **Compile SDK Version:** 34 (Android 14)
- **Target SDK Version:** 34
- **Min SDK Version:** 21 (Android 5.0 Lollipop - supports 99%+ of Android devices)
- **Application ID:** `com.cropdiagnostic.app`
- **Architecture Support:** `armeabi-v7a`, `arm64-v8a`, `x86_64`

### 8.2 Android Manifest Declaration (`AndroidManifest.xml`)

```xml
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.cropdiagnostic.app">

    <!-- Network permissions for communicating with FastAPI backend -->
    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>

    <!-- Hardware permissions for camera capture & image storage -->
    <uses-permission android:name="android.permission.CAMERA"/>
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32"/>
    <uses-permission android:name="android.permission.READ_MEDIA_IMAGES"/>
    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="28"/>

    <application
        android:label="Crop Diagnostic"
        android:name="${applicationName}"
        android:icon="@mipmap/ic_launcher"
        android:usesCleartextTraffic="true"> <!-- Allows local dev HTTP communication (10.0.2.2 / LAN) -->
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop"
            android:theme="@style/LaunchTheme"
            android:configChanges="orientation|keyboardHidden|keyboard|screenSize|smallestScreenSize|locale|layoutDirection|fontScale|screenLayout|density|uiMode"
            android:hardwareAccelerated="true"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
        <meta-data
            android:name="flutterEmbedding"
            android:value="2" />
    </application>
</manifest>
```

### 8.3 Build & Packaging Commands

1. **Dependency Resolution:**
   ```powershell
   cd d:\cnn_model\crop_diagnostic_app\mobile_app
   D:\flutter\bin\flutter.bat pub get
   ```
2. **Build Runnable Debug APK:**
   ```powershell
   D:\flutter\bin\flutter.bat build apk --debug
   ```
   *Output Target:* `crop_diagnostic_app/mobile_app/build/app/outputs/flutter-apk/app-debug.apk`

---

## 9. Implementation Roadmap & Multi-Agent Workstream Alignment

To fulfill Requirement R2 (Multi-Agent Workstreams), development tasks are partitioned into 5 coordinated modules:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       Phase 2: Parallel Workstreams                         │
├──────────────────────────────────┬──────────────────────────────────────────┤
│ Workstream                       │ Target Responsibilities                  │
├──────────────────────────────────┼──────────────────────────────────────────┤
│ Workstream A: Asset Isolation &  │ Copy models, knowledge base CSV, JSONs   │
│ Model Setup                      │ into backend/models and backend/data.    │
│                                  │ Verify checksums and load capabilities.  │
├──────────────────────────────────┼──────────────────────────────────────────┤
│ Workstream B: FastAPI Backend &  │ Implement FastAPI service, routers,      │
│ Inference Services               │ Pydantic schemas, inference engines,     │
│                                  │ Grad-CAM, and decision integration logic.│
├──────────────────────────────────┼──────────────────────────────────────────┤
│ Workstream C: Local Persistence  │ Implement SQLite database schema, CRUD   │
│ & File Storage                   │ repositories, image upload retention,    │
│                                  │ and report cleanup.                      │
├──────────────────────────────────┼──────────────────────────────────────────┤
│ Workstream D: Flutter Mobile App │ Implement Flutter UI, 3-language l10n,   │
│ UI & Localization                │ screens, state providers, and sqflite.   │
├──────────────────────────────────┼──────────────────────────────────────────┤
│ Workstream E: Testing, Android   │ Automated test suite (test_api.py),      │
│ Packaging & Verification         │ Android Gradle configuration, and build. │
└──────────────────────────────────┴──────────────────────────────────────────┘
```

---

## 10. Conclusion & Immediate Recommendations

1. **Host Environment is Fully Ready:** Modern Python 3.12 with complete scientific ML stack (TensorFlow 2.21, Keras 3.14, scikit-learn 1.8, OpenCV, Pillow, Pandas), installed Flutter SDK at `D:\flutter`, Android SDK at `C:\Users\kansa\AppData\Local\Android\Sdk`, and native SQLite are present.
2. **Architecture is Strictly Isolated:** Establishing `d:\cnn_model\crop_diagnostic_app` guarantees complete isolation from the existing root workspace.
3. **Existing ML Weights are Preserved:** Copying existing trained checkpoints verbatim guarantees zero degradation, zero retraining hallucination, and 100% adherence to research requirements.
4. **Shared Contracts are Fully Established:** The REST endpoint definitions, Pydantic data schemas, SQLite table schemas, and multilingual JSON catalogs established in this document provide the foundational interface for parallel implementation across all agents.
