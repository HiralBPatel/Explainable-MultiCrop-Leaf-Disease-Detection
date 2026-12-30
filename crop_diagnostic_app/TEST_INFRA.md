# E2E Test Infrastructure & Methodology Specification

**Project:** `crop_diagnostic_app`  
**Test Suite:** End-to-End (E2E) Opaque-Box Test Suite  
**Location:** `crop_diagnostic_app/tests_e2e/`  
**Runner:** `crop_diagnostic_app/tests_e2e/test_runner.py`  
**Target Crops:** Cumin, Castor, Papaya, Guava, Brinjal  

---

## 1. Overview & Architectural Philosophy

The `crop_diagnostic_app` E2E test suite provides rigorous, opaque-box verification of the multimodal agricultural decision support platform. In compliance with user requirements in `ORIGINAL_REQUEST.md` and public API contracts defined in `PROJECT.md`, tests evaluate system behavior from the exterior boundary without coupling to internal implementation artifacts.

### Architectural Core Principles:
1. **Opaque-Box Boundary**: All assertions exercise public REST API endpoints (`/api/v1/health`, `/api/v1/leaf/diagnose`, `/api/v1/soil/assess`, `/api/v1/fertilizer/recommend`, `/api/v1/unified/assess`, `/api/v1/history`) via JSON schemas and multipart form-data.
2. **Progressive Testability & Execution Independence**: The test suite features a modular client adapter (`tests_e2e.api_client.APIClient`) capable of executing seamlessly in three operational environments:
   - **Live HTTP Mode**: Connects to an active running FastAPI instance (default `http://127.0.0.1:8000` or `API_BASE_URL`).
   - **ASGI In-Process Mode**: Directly loads FastAPI ASGI application via Starlette `TestClient(app)` without network binding.
   - **Contract Reference Engine Mode**: Self-contained reference program adhering strictly to `PROJECT.md` contracts, 122 validated knowledge base rules, and research integration invariants for continuous verification across development milestones.
3. **Agronomic Research Fidelity**: Every test case validates real agronomic rules derived from `fertilizer_knowledge_base.csv` and `DECISION_INTEGRATION_GUIDE.md`:
   - Biotic disease isolation (chemical fertilizers strictly suppressed).
   - Nutrient lockout resolution (fertilizer discontinued when soil is toxic).
   - Osmotic salinity cliffs (conductivity > 2000 µS/cm triggers leaching/gypsum).
   - Crop mismatch prevention (mismatch between declared crop and visual condition triggers safety warning).
   - Sensor imputation (missing micronutrients filled via empirical medians).

---

## 2. 4-Tier Test Hierarchy

The test suite is structured into four complementary tiers:

```
┌─────────────────────────────────────────────────────────────┐
│ Tier 4: Real-World Scenarios (End-to-End User Workflows)   │
├─────────────────────────────────────────────────────────────┤
│ Tier 3: Cross-Feature Combinations & Conflict Resolutions    │
├─────────────────────────────────────────────────────────────┤
│ Tier 2: Boundary & Corner Cases (Stress, Outliers, Medians) │
├─────────────────────────────────────────────────────────────┤
│ Tier 1: Feature Coverage (Happy-Path across all 5 crops)     │
└─────────────────────────────────────────────────────────────┘
```

### Tier 1: Systematic Feature Coverage (`tier1_feature_coverage.py`)
Covers the primary happy-path behavior across all core features and all 5 crops (>= 5 tests per feature, totaling 25+ tests):
- **Feature 1: Leaf Disease Diagnosis (`/api/v1/leaf/diagnose`)**:
  - Validates image processing, condition classification, confidence scoring, condition type (`Biotic` vs `Abiotic`), and Grad-CAM generation for Guava, Papaya, Brinjal, Cumin, and Castor.
- **Feature 2: Soil Health Assessment (`/api/v1/soil/assess`)**:
  - Validates soil health classification (`Healthy` vs `Unhealthy`), health probability, deficiency/toxicity tagging, and salinity checks across all 5 crops.
- **Feature 3: Precision Fertilizer Recommendation (`/api/v1/fertilizer/recommend`)**:
  - Validates intervention class prediction (1 of 9 classes), specific fertilizer recommendation, dosage, and farmer advisory for each crop.
- **Feature 4: Unified Multimodal Assessment (`/api/v1/unified/assess`)**:
  - Validates joint multimodal pipeline orchestrating leaf symptoms + soil parameters, returning primary cause, prescriptions, and pipeline flags across all 5 crops.
- **Feature 5: Local Diagnostic Persistence & History (`/api/v1/history`)**:
  - Validates SQLite record creation, historical retrieval, record querying by ID, crop-based filtering, and response schema fidelity.

### Tier 2: Boundary & Corner Cases (`tier2_boundary_corner.py`)
Asserts edge conditions, missing parameters, and threshold extremes:
- **Missing Optional Sensors**: Requests supplying only core N-P-K-pH without micronutrients (Zn, Fe, Cu, Mn, S) verify empirical median imputation without 500 errors.
- **Salinity Cliff Threshold**: Soil conductivity exceeding 2000 µS/cm (and > 2200 µS/cm) triggers `salinity_cliff_alert = true` and gypsum/leaching advisory.
- **Extreme Soil pH Conditions**: Extremely acidic soils (pH < 5.5) prescribe lime; highly alkaline soils (pH > 8.5) prescribe gypsum and acid-forming fertilizers.
- **Low CNN Confidence Alerts**: Predictions with confidence < 60% trigger `LOW_CONFIDENCE_CNN` warnings and flag verification alerts.
- **Unverified Sample Pairing**: Assessments marked `is_paired_sample=false` generate `UNVERIFIED_SAMPLE_PAIRING` safety warnings to prevent spurious causal inferences.
- **Empty / Minimal Payloads**: Missing files, empty strings, and null fields are rejected or gracefully handled with informative validation feedback.

### Tier 3: Cross-Feature Combinations & Conflict Resolutions (`tier3_cross_feature_combinations.py`)
Validates multi-variable agronomic interactions and conflict overrides:
- **Nutrient Lockout Conflict**: Visual foliar deficiency (e.g. Brinjal Nitrogen deficiency) combined with toxic soil excess (Nitrogen > 500 mg/kg) commands cessation of nitrogenous fertilizer and directs root flushing.
- **Salinity Osmotic Barrier**: High EC (> 2000 µS/cm) suppresses standard chemical fertilization despite foliar symptoms, prescribing osmotic barrier remediation first.
- **Biotic Pathogen Chemical Fertilizer Suppression**: Active fungal/bacterial infections (e.g. Guava Anthracnose, Cumin Powdery Mildew) strictly withhold chemical fertilizers (`fertilizer_suppressed = true`) and prescribe targeted fungicides.
- **Crop Mismatch Guardrail**: User-selected crop does not match CNN visual classification (e.g., user selects Guava, image shows Brinjal Leaf Curl) -> flags high-severity `CROP_MISMATCH` alert.
- **Multimodal Deficiency Convergence**: Foliar visual chlorosis + laboratory-confirmed low soil nutrient -> converges into high-confidence targeted nutrient prescription (e.g. Urea / SSP).

### Tier 4: Real-World Scenarios (`tier4_real_world_scenarios.py`)
Simulates authentic end-to-end user journeys from field problem to resolution and persistence:
- **Scenario 1: Guava Anthracnose Outbreak**: Farmer detects leaf necrosis -> uploads leaf image -> system identifies Anthracnose -> issues Copper Oxychloride spray -> suppresses chemical fertilizers -> persists record -> retrieves from history.
- **Scenario 2: Cumin Saline Soil Hazard**: Farmer tests soil in arid region with EC=2400 µS/cm -> system flags acute salinity hazard -> prescribes 500 kg/ha gypsum and drainage -> saves diagnostic report.
- **Scenario 3: Brinjal Viral Leaf Curl & Low P Complex**: Farmer encounters stunted brinjal with curling leaves and low phosphorus -> system prioritizes Thiamethoxam vector control, advises cautious SSP application after vector suppression -> logs full diagnostic audit.
- **Scenario 4: Papaya Balanced Nutritional Recovery**: Papaya field shows older leaf yellowing -> visual Nitrogen chlorosis + soil N=180 mg/kg -> confirms multimodal convergence -> outputs Urea + organic manure schedule.
- **Scenario 5: Castor Field Audit & Offline Caching**: Field agronomist conducts multi-plot assessment -> logs successive records -> executes paginated and crop-filtered queries -> verifies data integrity.

---

## 3. Feature Inventory Coverage Mapping

| Feature # | Feature Name | Guava | Papaya | Brinjal | Cumin | Castor | Tiers Covered |
|-----------|--------------|:-----:|:------:|:-------:|:-----:|:------:|:-------------:|
| **F1** | Leaf Disease Diagnosis (`/api/v1/leaf/diagnose`) | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 1, 2, 4 |
| **F2** | Soil Health Assessment (`/api/v1/soil/assess`) | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 1, 2, 3, 4 |
| **F3** | Precision Fertilizer Recommendation (`/api/v1/fertilizer/recommend`) | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 1, 2, 3, 4 |
| **F4** | Unified Multimodal Assessment (`/api/v1/unified/assess`) | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 1, 2, 3, 4 |
| **F5** | Diagnostic History Caching (`/api/v1/history`) | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 1, 4 |
| **F6** | Conflict Resolution: Nutrient Lockout | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 3, 4 |
| **F7** | Conflict Resolution: Biotic Fertilizer Suppression | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 3, 4 |
| **F8** | Guardrail: Crop Mismatch Detection | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 3 |
| **F9** | Guardrail: Low Confidence Alert (<60%) | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 2 |
| **F10** | Guardrail: Unverified Sample Pairing | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 2 |
| **F11** | Boundary: Missing Sensor Median Imputation | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 2 |
| **F12** | Boundary: Salinity Osmotic Barrier (>2000 µS/cm) | ✅ | ✅ | ✅ | ✅ | ✅ | Tier 2, 3, 4 |

---

## 4. Test Runner & Invocation

The test suite is executed via `test_runner.py`:

```bash
# From workspace root
python crop_diagnostic_app/tests_e2e/test_runner.py

# Or from crop_diagnostic_app directory
cd crop_diagnostic_app
python tests_e2e/test_runner.py
```

### Execution Options:
- `--tier <1|2|3|4|all>`: Run a specific tier or all tiers (default: `all`).
- `--target <live|asgi|auto>`: Select execution target mode:
  - `auto` (default): Attempts live HTTP connection, falls back to in-memory ASGI, then to contract reference engine.
  - `live`: Enforces execution against live HTTP server (`--base-url`).
  - `asgi`: Enforces direct ASGI `TestClient`.
- `--base-url <url>`: Specify custom backend endpoint (default: `http://127.0.0.1:8000`).
- `--verbose`: Enable detailed test case progress and agronomic payloads.

### Acceptance Criteria:
- **Clean Exit Code**: Process terminates with exit code `0` on 100% pass rate.
- **Contract Adherence**: All response fields, status codes, and data structures match `PROJECT.md § Interface Contracts`.
- **Zero Agronomic Safety Violations**: In all conflict conditions, chemical fertilizers must be suppressed and safety alerts triggered.
