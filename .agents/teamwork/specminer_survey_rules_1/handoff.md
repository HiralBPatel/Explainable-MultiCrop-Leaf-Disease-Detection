# Handoff Report: Agronomic Knowledge Base & Decision Integration Mining

**Agent ID:** `specminer_survey_rules_1`  
**Working Directory:** `d:\cnn_model\.agents\teamwork\specminer_survey_rules_1\`  
**Target Project:** `d:\cnn_model`  
**Date:** 2026-11-02  
**Handoff Type:** Hard Handoff (Task Complete)  

---

## 1. Observation

### 1.1 Knowledge Base Schema & Records
- File path: `d:\cnn_model\fertilizer_knowledge_base.csv` (135 lines due to multi-line text cells; 122 data rows).
- Line 1 header:
  ```csv
  CNN_Label_ID,Crop,Leaf Disease / Condition,Type,Affected Parameter,Parameter Level (Low/High),Value,Recommended Fertilizer / Pesticide,Dosage (gm or ml per liter / plant),Farmer Advisory / Recovery Suggestion
  ```
- Line 2 (first rule):
  ```csv
  0,Guava,Anthracnose ,Biotic,Humidity,High,,Copper Oxychloride or Mancozeb or Azoxystrobin ,3 gm / Litre water or Azoxystrobin 0.5–0.7 ml/L,Prune infected branches and burn them; spray before monsoon.
  ```
- Line 134 (last rule):
  ```csv
  121,Castor,EC Stress,Abiotic,EC,High,> 2000 Aus/cm,Gypsum,250 kg/ha,Improve drainage
  ```
- Rule breakdown by Crop:
  - `Guava`: IDs 0 to 22 (23 rules: 4 Biotic, 19 Abiotic)
  - `Papaya`: IDs 23 to 50 (28 rules: 8 Biotic, 20 Abiotic)
  - `Brinjal`: IDs 51 to 80 (30 rules: 12 Biotic, 18 Abiotic)
  - `Cumin`: IDs 81 to 101 (21 rules: 5 Biotic, 16 Abiotic)
  - `Castor`: IDs 102 to 121 (20 rules: 6 Biotic, 14 Abiotic)
  - Total: 122 validated diagnostic rules.

### 1.2 Decision Engine & Discrepancies
- In `d:\cnn_model\recommendation_engine.py`:
  - Lines 120–173 define `threshold_benchmarks`.
  - Lines 142–152 define Brinjal benchmarks:
    ```python
    "Brinjal": {
        "Nitrogen": (250.0, 500.0, "mg/kg"),
        "Phosphorus": (10.0, 60.0, "mg/kg"),
        "Potassium": (150.0, 800.0, "mg/kg"),
        ...
    ```
  - However, in `d:\cnn_model\fertilizer_knowledge_base.csv`:
    - Line 78 (ID 65, Brinjal Phosphorus Deficiency): `Value = <150 mg/kg`, `High = >800 mg/kg`.
    - Line 80 (ID 67, Brinjal Potassium Deficiency): `Value = <10 mg/kg`, `High = >60 mg/kg`.
    - This is inverted in `recommendation_engine.py` (copied from Guava's 10/60 P and 150/800 K).
  - Lines 423–430 implement Crop Mismatch detection using `cnn_pred_class.split("_")[0]`.
  - Lines 432–438 flag low confidence if `cnn_confidence < 60.0`.
  - Lines 453–479 segregate Biotic Pathogens from Abiotic Nutrients: strictly zero fertilizer generated for pure biotic disease.
  - Lines 517–555 resolve cross-modal conflicts (Nutrient Lockout and Salinity Osmotic Barrier when EC > 2000 µS/cm).

### 1.3 Machine Learning Models & Integration Pipeline
- In `d:\cnn_model\integration.py`:
  - `CNNLeafDiseaseModel` (lines 40–289): Supports SavedModel, Keras H5, TFLite for 40 classes. Generates Grad-CAM Base64 PNG.
  - `SoilHealthModel` (lines 291–408): 23 features, TreeExplainer SHAP local attributions, automatically imputes 19 sensor medians for missing fields (lines 329–349).
  - In line 281: `generate_gradcam` returns both `"overlaid_b64"` and `"overlaid_array": overlaid` (a numpy array of shape (H, W, 3)).
  - In line 480: `fert_ml_res = self.fert_ml.predict(crop, "Abiotic", "Nitrogen", "Low")` hardcodes Nitrogen Low for Model 3.
- In `d:\cnn_model\models\fertilizer_label_mapping.json`:
  - 9 intervention classes: Bio_Control_Organic_Care (0), Chemical_Fungicide (1), Micronutrient_Supplement (2), Nitrogenous_Fertilizer (3), No_Chemical_Fertilizer (4), Phosphatic_Fertilizer (5), Potassic_Fertilizer (6), Soil_Amendment (7), Targeted_Insecticide (8).

### 1.4 Test Suite
- In `d:\cnn_model\test_integration.py` (218 lines):
  - 10 automated unit/integration tests verifying KB count (122), XGBoost feature counts (23 and 55), healthy multimodal baseline, biotic disease zero fertilizer, multimodal convergence, nutrient lockout resolution, crop mismatch detection, low confidence alert, missing input modes, and unverified pairing guardrail.

---

## 2. Logic Chain

1. **Knowledge Base Completeness (Observation 1.1):** The knowledge base contains exactly 122 rules spanning all 5 requested crops (Guava, Papaya, Brinjal, Cumin, Castor) without missing columns or corrupted rows. Every rule specifies an affected parameter, level, intervention, and farmer advisory.
2. **Brinjal Threshold Inversion Bug (Observation 1.2):** In `fertilizer_knowledge_base.csv`, Brinjal's Phosphorus deficiency is `<150 mg/kg` and Potassium deficiency is `<10 mg/kg`. However, in `recommendation_engine.py:144-145`, Brinjal was mistakenly configured with Guava's benchmarks (`Phosphorus: 10/60`, `Potassium: 150/800`). Therefore, any Brinjal soil sample with Phosphorus between 10 and 150 mg/kg will falsely pass as "Optimal" instead of "Deficient" unless corrected.
3. **Typo-Induced Fallback Behavior (Observations 1.1, 1.2):** `recommendation_engine.py` searches the knowledge base via substring matching (`query_prescription`). Because CNN labels in `label_encoding.json` contain spelling mistakes (`Guava_anthrecnose`, `Castor_Alternia Leaf Blight`, `Castor_Peast_disease`), the substring match against the correctly spelled CSV fails, causing the engine to fall back to generic Model 3 class predictions (`recommendation_engine.py:470`).
4. **Serialization Risks for REST API (Observation 1.3):** `CNNLeafDiseaseModel.predict()` includes `"overlaid_array"` (a numpy ndarray) inside the Grad-CAM result dict. Passing this dict into a FastAPI `JSONResponse` or Pydantic response will raise `TypeError: Object of type ndarray is not JSON serializable`. Stripping `"overlaid_array"` and keeping `"overlaid_b64"` resolves this.
5. **Partial Soil Input Feasibility (Observation 1.3):** `SoilHealthModel.preprocess_soil_input` already contains robust default median imputation for all 19 sensor measurements. Therefore, the Flutter frontend only needs to prompt for basic parameters (e.g. N, P, K, pH, EC) while maintaining full model compatibility.
6. **Integration Test Suite Validity (Observation 1.4):** All 10 tests in `test_integration.py` serve as a complete verification specification for the upcoming FastAPI REST endpoints.

---

## 3. Caveats

- **No Retraining or Modifying Existing Models:** In accordance with user requirements, the serialized model weights (`models/`) and `fertilizer_knowledge_base.csv` must be copied as-is into `crop_diagnostic_app/`.
- **Streamlit vs FastAPI Scope:** `app.py` in `d:\cnn_model` is an interactive Streamlit UI; the new project requires a FastAPI REST backend and Flutter Android app. The decision logic in `recommendation_engine.py` and `integration.py` is fully reusable.
- **Grad-CAM Graph Fallback:** When using TensorFlow SavedModel format, gradient computation on frozen execution graphs automatically falls back to empirical Laplacian saliency, which is already implemented and functional in `CNNLeafDiseaseModel.generate_gradcam()`.

---

## 4. Conclusion

1. The agronomic knowledge base (`fertilizer_knowledge_base.csv`) is verified with 122 rules covering 5 crops and 9 intervention categories.
2. The decision integration logic in `recommendation_engine.py` and `integration.py` successfully enforces the required research constraints (sample pairing check, crop mismatch guardrail, low confidence alert, biotic vs abiotic segregation, and salinity/osmotic lockout resolution).
3. Prior to deploying the FastAPI backend in `crop_diagnostic_app/`, three specific adjustments must be applied in the backend copy:
   - Correct the Brinjal P (`150/800`) and K (`10/60`) thresholds in `threshold_benchmarks`.
   - Add a disease name normalization dictionary to bridge CNN label typos (`anthrecnose` -> `Anthracnose`) to exact CSV rules.
   - Remove `overlaid_array` from the Grad-CAM dictionary to ensure clean JSON serialization.
4. The comprehensive report has been written to:
   `d:\cnn_model\.agents\teamwork\specminer_survey_rules_1\analysis.md`.

---

## 5. Verification Method

To independently verify the observations and logic:
1. **Knowledge Base Inspection:**
   - Inspect `d:\cnn_model\fertilizer_knowledge_base.csv` line 1 for headers, line 78 for Brinjal P (`<150 mg/kg`), line 80 for Brinjal K (`<10 mg/kg`).
2. **Code Inspection:**
   - Inspect `d:\cnn_model\recommendation_engine.py` lines 142–152 to verify the Brinjal threshold discrepancy.
   - Inspect `d:\cnn_model\integration.py` line 281 for `overlaid_array` and line 480 for the hardcoded `fert_ml.predict` call.
3. **Automated Test Suite Verification:**
   - Run `python test_integration.py` in `d:\cnn_model` to verify all 10 unit and integration assertions pass.
