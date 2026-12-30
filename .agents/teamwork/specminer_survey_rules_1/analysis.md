# Agronomic Knowledge Base, Recommendation Engine & Decision Integration Specification Report

**Document ID:** MADSS-SPEC-MINING-001  
**Target Repository:** `d:\cnn_model`  
**Date:** 2026-11-02  
**Agent:** Specification Miner (`specminer_survey_rules_1`)  
**Status:** Completed Analysis  

---

## 1. Executive Summary

This specification mining report delivers a comprehensive analysis of the agronomic knowledge base, recommendation engine, multimodal decision integration pipeline, and automated test suites in `d:\cnn_model`. 

The system implements a **Decision-Level Integration Architecture** for five target crops:
1. **Guava** (*Psidium guajava*)
2. **Papaya** (*Carica papaya*)
3. **Brinjal / Eggplant** (*Solanum melongena*)
4. **Cumin** (*Cuminum cyminum*)
5. **Castor** (*Ricinus communis*)

Rather than performing early fusion (which suffers from severe spatiotemporal decoupling and data hallucination risks), each domain model operates independently:
- **Model 1: CNN Leaf Disease Vision** (40 classes, 96.86% accuracy on EfficientNet-B0) with Grad-CAM explainability.
- **Model 2: Soil Health Classifier** (XGBoost, 23 features, binary 0=Unhealthy / 1=Healthy, 91.81% test accuracy) with TreeExplainer SHAP local feature attribution.
- **Model 3: Precision Fertilizer Recommendation Engine** (XGBoost, 55 features, 9 agronomic intervention classes, 96.01% 5-fold CV accuracy).
- **Knowledge Base (`fertilizer_knowledge_base.csv`)**: 122 expert-validated crop diagnostic rules defining exact physiological thresholds, chemical/organic interventions, dosages, and field recovery advisories.
- **Decision Engine (`recommendation_engine.py`)**: Transparent rule-based synthesis resolving cross-modal conflicts (such as foliar deficiency symptoms under toxic soil excess or salinity osmotic lockout), enforcing crop identity matching, segregating biotic pathogens from abiotic nutrient deficits, and formatting actionable prescriptions.

---

## 2. Knowledge Base Analysis (`fertilizer_knowledge_base.csv`)

### 2.1 File Overview & Schema Definition
The file `fertilizer_knowledge_base.csv` is located at `d:\cnn_model\fertilizer_knowledge_base.csv`. It contains **122 validated diagnostic rules** indexed from `0` to `121` under the primary key `CNN_Label_ID`.

| Column # | Column Header | Data Type | Nullable | Description & Domain |
|---|---|---|---|---|
| 1 | `CNN_Label_ID` | Integer | No | Unique sequential rule identifier (0 to 121) |
| 2 | `Crop` | String | No | Crop name: `Guava`, `Papaya`, `Brinjal`, `Cumin`, `Castor` |
| 3 | `Leaf Disease / Condition` | String | No | Name of pathological disease or nutritional disorder |
| 4 | `Type` | String | No | Categorical: `Biotic` (infectious pathogen) or `Abiotic` (nutritional/environmental) |
| 5 | `Affected Parameter` | String | No | Parameter or causal agent (e.g. `Humidity`, `Soil Nitrogen (N)`, `EC`, `pH`, `Boron`) |
| 6 | `Parameter Level (Low/High)` | String | Yes | Categorical state: `Low`, `High`, `Mod`, or blank/unspecified |
| 7 | `Value` | String | Yes | Quantitative threshold benchmark or environmental trigger condition |
| 8 | `Recommended Fertilizer / Pesticide` | String | Yes | Prescribed chemical product, organic amendment, or bio-agent |
| 9 | `Dosage (gm or ml per liter / plant)` | String | Yes | Application rate, concentration, or per-area dosage |
| 10 | `Farmer Advisory / Recovery Suggestion` | String | Yes | Actionable cultural, irrigation, or field management advisory |

### 2.2 Distribution by Crop and Etiology
The 122 rules are strictly segmented across the 5 crops:

| Crop Name | Rule ID Range | Total Rules | Biotic Rules | Abiotic Rules | Primary Disorders Covered |
|---|---|---|---|---|---|
| **Guava** | 0 – 22 | 23 | 4 | 19 | Anthracnose, Wilt, Cercospora, Algal leaf spot, Zn, Fe, N, K, P, pH, EC, S, Cl, B |
| **Papaya** | 23 – 50 | 28 | 8 | 20 | Powdery Mildew, Anthracnose, Black spot, Mosaic, Leaf Curl, Ring Spot, Blight, Root Rot, Zn, Fe, N, K, P, pH, EC, S, Cl, B |
| **Brinjal** | 51 – 80 | 30 | 12 | 18 | Leaf Spot, Phomopsis, Bacterial Wilt, Little Leaf, Leaf Curl, Borer, Blights, Damping Off, Root Rot, Pests, Mites, N, P, K, Zn, Fe, B, S, Mg, pH, EC, Cl |
| **Cumin** | 81 – 101 | 21 | 5 | 16 | Alternaria, Fusarium Wilt, Powdery Mildew, Aphids, Thrips, N, P, K, Zn, Fe, S, pH, EC, Moisture Stress/Excess |
| **Castor** | 102 – 121 | 20 | 6 | 14 | Fusarium Wilt, Cercospora, Alternaria, Semilooper, Capsule Borer, Leaf Miner, N, P, K, Zn, Fe, S, pH, EC |
| **TOTAL** | **0 – 121** | **122** | **35** | **87** | **Complete crop protection & fertility spectrum** |

### 2.3 Parameter & Critical Threshold Taxonomy
The knowledge base specifies exact critical threshold benchmarks for evaluating soil measurements:

| Soil / Plant Parameter | Deficient Benchmark (`Low`) | Toxic / Excess Benchmark (`High`) | Units | Agronomic Implications |
|---|---|---|---|---|
| **Soil Nitrogen (N)** | `< 250` | `> 500` | mg/kg | Low: Chlorosis of older leaves; High: Excessive vegetative growth, disease susceptibility |
| **Phosphorus (P)** (Guava, Papaya) | `< 10` | `> 60` | mg/kg | Low: Poor root development & flowering; High: Micronutrient (Zn/Fe) lockout |
| **Phosphorus (P)** (Brinjal, Cumin, Castor) | `< 150` | `> 800` | mg/kg | Low: Stunted root establishment; High: Zinc/Iron uptake blockage |
| **Potassium (K)** (Guava, Papaya) | `< 150` | `> 800` | mg/kg | Low: Marginal leaf necrosis, poor fruit size/sweetness; High: Ca/Mg deficiency |
| **Potassium (K)** (Brinjal, Cumin, Castor) | `< 10` | `> 60` | mg/kg | Low: Marginal scorch, weak stems; High: Induced Ca/Mg deficiency |
| **Soil Zinc (Zn)** | `< 0.5` | `> 5.0` | mg/kg | Low: Bronzing, little leaf, interveinal chlorosis; High: Root toxicity |
| **Iron (Fe)** | `< 4.0` | `> 50.0` | mg/kg | Low: Severe chlorosis in young leaves; High: Iron toxicity, bronzing |
| **Sulphur (S)** | `< 5.0` | `> 50.0` | mg/kg | Low: Yellowing of young leaves, low oil content in spices; High: Soil acidification |
| **Boron (B)** | `< 0.5` | `> 2.0` | mg/kg | Low: Fruit cracking, deformed apical buds; High: Leaf tip necrosis |
| **Soil pH** | `< 5.5` (Acidic) | `> 8.5` (Alkaline) | pH units | Low: Al/Mn toxicity, P fixation; High: Micronutrient immobilization |
| **Electrical Conductivity (EC)** | — | `> 2000` | µS/cm | High: Osmotic stress, root dehydration, salt burn |
| **Chloride (Cl) / HCl** | `< 0.5` | `> 10.0` | mg/kg or meq/L | High: Chloride toxicity, leaf tip scorch |
| **Magnesium (Mg)** (Brinjal) | `< 1.0` | — | meq/100g | Low: Interveinal chlorosis on older leaves |

### 2.4 Allowed Intervention Outputs & Formulations
The knowledge base maps these conditions into concrete chemical, organic, and cultural interventions:

1. **Nitrogen Interventions:**
   - Low: `Urea or Ammonium Sulphate` (Foliar: 15–20 g/L water; Soil: split application).
   - High: `No Chemical Fertilizer (Cease Application)`; apply MOP/SSP and irrigate to leach.
2. **Phosphorus Interventions:**
   - Low: `Single Super Phosphate (SSP) or Bone meal` (50–300 g/plant or 50 kg/ha basal DAP).
   - High: Cease SSP/DAP; apply `ZnSO₄ & FeSO₄ foliar sprays`.
3. **Potassium Interventions:**
   - Low: `Muriate of Potash (MOP)` (100–250 g/tree) or `Wood ash` (1–1.5 kg/tree) or `Sulphate of Potash (SOP)` (for salt-sensitive cumin).
   - High: Cease MOP; apply `Calcium nitrate 1%` and `Magnesium sulphate 1%` foliar sprays.
4. **Micronutrient Interventions:**
   - Zinc Low: `Zinc Sulphate (ZnSO₄)` (5 g/L water or 0.5% foliar spray) or `Panchgavya 3%`.
   - Iron Low: `Ferrous Sulphate (FeSO₄)` (0.5% foliar spray: 5 g FeSO₄ + 2.5 g lime/L) or `Jeevamrut drenching`.
   - Boron Low: `Borax or Solubor` (0.1% spray: strictly once, toxic if excess).
   - Sulphur Low: `Bentonite Sulphur` (20 kg/ha) or `Elemental Sulphur` (25 kg/ha) or `Gypsum` (200 kg/ha).
   - Magnesium Low: `Magnesium Sulphate` (5 g/L foliar spray).
5. **Soil Amendments (pH & Salinity):**
   - High EC / Salinity: `Agricultural Gypsum` (250–500 kg/ha or 200 g/m²) + `Leaching irrigation`.
   - High pH (Alkaline > 8.5): `Gypsum` (500 g/m²), `FeSO₄ + ZnSO₄` (25 kg/ha each), `FYM/compost`.
   - Low pH (Acidic < 5.5): `Agricultural Lime` (250 g/m²).
6. **Plant Protection (Biotic Pathogens):**
   - Fungal Blights / Spots: `Mancozeb` (2–2.5 g/L), `Copper Oxychloride` (3 g/L), `Carbendazim` (1 g/L), `Chlorothalonil` (2 g/L).
   - Powdery Mildew: `Hexaconazole` (1 ml/L), `Wettable Sulphur` (2 g/L), `Sulphur Powder 300 Mesh` (25 kg/ha dusting).
   - Soil-borne Wilts / Root Rots: `Trichoderma viride` (2.5 kg/ha soil / 5 g/kg seed / 2 g/L drench).
   - Insect Pests / Vectors: `Imidacloprid` (0.3 ml/L), `Thiamethoxam` (0.3–0.5 g/L), `Dimethoate` (0.3 ml/L), `Emamectin Benzoate` (0.4 g/L), `Profenofos` (20 ml/10 L).

---

## 3. Integration & Recommendation Engine Architecture

### 3.1 Codebase Structure
The integration and recommendation logic is implemented across two core modules:
1. `d:\cnn_model\recommendation_engine.py` (638 lines):
   - `AgronomicKnowledgeBase`
   - `FertilizerMLModel` (XGBoost Model 3 wrapper)
   - `DecisionEngine` (Synthesis & conflict resolution)
2. `d:\cnn_model\integration.py` (496 lines):
   - `CNNLeafDiseaseModel` (EfficientNet/ResNet/TFLite inference + Grad-CAM)
   - `SoilHealthModel` (XGBoost Model 1 inference + TreeExplainer SHAP)
   - `MultimodalIntegrationSystem` (Main controller)

### 3.2 Component Specifications & Interfaces

```
                           ┌──────────────────────────────────────────────┐
                           │          MultimodalIntegrationSystem         │
                           │           (integration.py:410-496)           │
                           └──────────────────────┬───────────────────────┘
                                                  │
                 ┌────────────────────────────────┼────────────────────────────────┐
                 ▼                                ▼                                ▼
   ┌───────────────────────────┐    ┌───────────────────────────┐    ┌───────────────────────────┐
   │    CNNLeafDiseaseModel    │    │      SoilHealthModel      │    │     FertilizerMLModel     │
   │  (integration.py:40-289)  │    │  (integration.py:291-408) │    │(recommendation_engine:246)│
   └─────────────┬─────────────┘    └─────────────┬─────────────┘    └─────────────┬─────────────┘
                 │                                │                                │
                 │ leaf_diagnosis                 │ soil_health_result             │ fert_prediction
                 └───────────────────┐            │            ┌───────────────────┘
                                     │            │            │
                                     ▼            ▼            ▼
                         ┌─────────────────────────────────────────────────────┐
                         │                    DecisionEngine                   │
                         │           (recommendation_engine.py:349-637)        │
                         │  - Enforces Scientific Constraints                  │
                         │  - Cross-Modal Conflict Resolution                  │
                         │  - AgronomicKnowledgeBase Lookup                    │
                         └──────────────────────────┬──────────────────────────┘
                                                    │
                                                    ▼
                         ┌─────────────────────────────────────────────────────┐
                         │                 synthesized_decision                │
                         │ (Risk, Warnings, Protection, Fertilizer, Amendments)│
                         └─────────────────────────────────────────────────────┘
```

#### A. `AgronomicKnowledgeBase` (`recommendation_engine.py:22-243`)
- **Constructor:** `__init__(csv_path="fertilizer_knowledge_base.csv", lookup_json="models/fertilizer_prescriptions_lookup.json")`
- **Public Methods:**
  1. `get_crop_records(crop: str) -> pd.DataFrame`: Filters KB records by crop name (case-insensitive).
  2. `query_prescription(crop: str, condition_or_param: str, level: Optional[str] = None) -> List[Dict[str, Any]]`: Substring-matches condition/parameter against KB records; returns matching chemical, dosage, advisory.
  3. `evaluate_nutrient_thresholds(crop: str, soil_readings: Dict[str, float]) -> List[Dict[str, Any]]`: Compares raw numerical soil readings against crop-specific benchmarks (`threshold_benchmarks`). Returns list of diagnosed nutrient issues (`Deficient`, `Excess / Toxicity`, or `Salinity Stress`).

#### B. `FertilizerMLModel` (`recommendation_engine.py:246-347`)
- **Constructor:** Loads `models/xgb_fertilizer_recommendation_best.joblib`, `models/fertilizer_model_features.json` (55 features), and `models/fertilizer_label_mapping.json` (9 intervention classes).
- **Public Methods:**
  1. `clean_affected_parameter(p: str) -> str`: Normalizes raw parameter strings into 17 standardized tokens (`Nitrogen`, `Phosphorus`, `Potassium`, `Zinc`, `Iron`, `Sulphur`, `Boron`, `Magnesium`, `Salinity_EC_Cl`, `pH`, `Soil_Moisture`, `Humidity`, `Virus`, `Fungus`, `Pest_Insect`, `Bacteria`, `Weather_Stress`).
  2. `predict(crop: str, condition_type: str, affected_param: str, param_level: str) -> Dict[str, Any]`:
     - Creates one-hot aligned vector for `Crop_{crop}`, `Type_{type}`, `Param_Clean_{param}`, `Parameter Level (Low/High)_{level}`, `Param_x_Level_{param_x_level}`.
     - Returns: `predicted_class` (e.g. `Nitrogenous_Fertilizer (Urea)`), `predicted_class_idx` (0-8), `confidence` (%), `top_3_predictions`.

#### C. `DecisionEngine` (`recommendation_engine.py:349-637`)
- **Constructor:** `__init__(kb: AgronomicKnowledgeBase, fert_ml: FertilizerMLModel)`
- **Core Method:** `synthesize(crop: str, cnn_result: Optional[Dict], soil_health_result: Optional[Dict], raw_soil_readings: Optional[Dict[str, float]], is_paired_sample: bool = True) -> Dict[str, Any]`
- **Returned Dictionary Schema:**
  ```json
  {
    "crop": "Guava",
    "is_paired_sample": true,
    "input_modes": {
      "leaf_image_provided": true,
      "soil_measurements_provided": true
    },
    "warnings_and_conflicts": [
      {
        "type": "NUTRIENT_LOCKOUT_CONFLICT | SALINITY_INDUCED_LOCKOUT | CROP_MISMATCH | LOW_CONFIDENCE_CNN | UNVERIFIED_SAMPLE_PAIRING | MISSING_INPUTS",
        "severity": "CRITICAL | HIGH | MODERATE",
        "message": "Detailed agronomic explanation..."
      }
    ],
    "plant_protection_advisory": [
      {
        "Target_Condition": "Anthracnose",
        "Diagnosis_Source": "Leaf CNN (Visual Pathogen)",
        "Recommended_Protection": "Copper Oxychloride or Mancozeb",
        "Prescribed_Dosage": "3 gm / Litre water",
        "Farmer_Advisory": "Prune infected branches and burn them..."
      }
    ],
    "fertilizer_prescriptions": [
      {
        "Nutrient": "Nitrogen",
        "Diagnosis_Type": "Multimodal Convergence | Soil Chemical Deficiency | Foliar Visual Deficiency",
        "Recommended_Fertilizer": "Urea or Ammonium Sulphate",
        "Prescribed_Dosage": "15-20 gm / Litre water",
        "Farmer_Advisory": "Apply as foliar spray to correct yellowing..."
      }
    ],
    "soil_amendments_and_recovery": [
      {
        "Intervention": "Soil Amendment (Gypsum/Flushing) | Cease Fertilizer & Flush Soil | Soil pH Correction",
        "Target": "Salinity Stress (EC > 2000 µS/cm)",
        "Prescription": "Gypsum @ 200 g/m² + leaching irrigation",
        "Advisory": "Apply agricultural gypsum to displace excess sodium..."
      }
    ],
    "agronomic_summary": "Synthesized natural language summary for farmer...",
    "overall_risk_level": "Low | Moderate | High | Unknown"
  }
  ```

#### D. `CNNLeafDiseaseModel` (`integration.py:40-289`)
- **Checkpoints Evaluated:** `models/efficientnetb0/efficientnetb0_final_savedmodel` (256×256), `models/resnet50/resnet50_final_savedmodel` (224×224), `models/cnn/cnn_baseline.h5`, `models/tflite/model_quantized.tflite`.
- **Public Methods:**
  1. `preprocess_image(image_input) -> Tuple[np.ndarray, np.ndarray]`: Returns normalized `(1, H, W, 3)` float32 tensor `[0.0, 1.0]` and resized RGB uint8 display image.
  2. `predict(image_input) -> Dict[str, Any]`: Computes forward pass, top-3 candidates, probabilities list, and calls `generate_gradcam()`.
  3. `generate_gradcam(batch_tensor, display_img, pred_idx) -> Dict[str, Any]`: Computes gradient-weighted class activation mapping (or Laplacian saliency for frozen SavedModels); returns base64 PNG heatmap overlay and numpy array.

#### E. `SoilHealthModel` (`integration.py:291-408`)
- **Features:** 23 features (19 sensor/spectral + 4 one-hot crop indicators).
- **Default Imputation:** Missing numerical features in `soil_dict` are automatically imputed using empirical dataset medians:
  `{'pH': 7.2, 'Conductivity': 1200.0, 'Nitrogen': 320.0, 'Phosphorus': 28.0, 'Potassium': 280.0, 'Copper': 1.2, 'Ferrous': 12.0, 'Manganese': 8.5, 'Sulphur': 18.0, 'Zinc': 1.8, 'LAI': 2.4, 'TII': 35.0, 'ARI': 0.12, 'RBI': 0.85, 'CRI': 1.4, 'FAI': 0.65, 'MRI': 1.1, 'HCI': 1.5, 'C/N_Ratio': 12.5}`.
- **One-Hot Encoding:** Encodes `Crop_Name_Castor`, `Crop_Name_Cumin`, `Crop_Name_Guava`, `Crop_Name_Papaya`. All zeros represents baseline reference `Brinjal`.
- **Explainability:** Computes SHAP attributions via `shap.TreeExplainer(model)` and extracts top 6 dominant drivers (`feature`, `shap_value`, `measured_value`, `direction`).

#### F. `MultimodalIntegrationSystem` (`integration.py:410-496`)
- **Orchestration Method:** `process_sample(crop, image_input, soil_readings, is_paired_sample=True, sample_id=None)`
- Assembles reports from CNN model, Soil Health model, Fertilizer ML model, and Decision Engine into a unified JSON structure.

---

## 4. Complete Decision Integration Flow

The complete decision logic proceeds through six sequential validation stages:

```
[Incoming Request]
  ├── crop: "Guava"
  ├── image_input: <Leaf Photo>
  ├── soil_readings: {pH, EC, N, P, K, ...}
  └── is_paired_sample: bool
         │
         ▼
[Stage 1: Input Availability & Pairing Verification]
  ├── Neither provided? ────────► Flag MISSING_INPUTS, Risk=Unknown, Abort.
  └── Both provided but is_paired_sample=False? ─► Flag UNVERIFIED_SAMPLE_PAIRING.
         │
         ▼
[Stage 2: Leaf Vision Evaluation & Guardrails]
  ├── Crop Mismatch Check: Predicted prefix != crop? ─► Flag CROP_MISMATCH (Severity=HIGH).
  ├── Confidence Check: Confidence < 60%? ───────────► Flag LOW_CONFIDENCE_CNN (Severity=MODERATE).
  └── Condition Classification:
        ├── "healthy" in label ──────► cnn_etiology = "Healthy"
        ├── "nitrogen" / "phosphorus" / "potassium" / "magnesium" ──► cnn_etiology = "Abiotic_Nutritional"
        └── otherwise ───────────────► cnn_etiology = "Biotic_Pathogen"
         │
         ▼
[Stage 3: Biotic Pathogen Segregation (Rule 3)]
  └── If cnn_etiology == "Biotic_Pathogen":
        ├── Set Risk = "High".
        ├── Query KB for exact chemical/dosage/advisory (or fallback to ML Model 3).
        └── STRICTLY SUPPRESS fertilizer generation from leaf vision!
         │
         ▼
[Stage 4: Soil Benchmark Evaluation (Rule 2)]
  ├── Evaluate raw soil readings against crop-specific thresholds (N, P, K, Zn, Fe, S, B, pH, EC).
  └── Detect soil health classification & Salinity Stress (EC > 2000 µS/cm).
         │
         ▼
[Stage 5: Cross-Modal Conflict Resolution & Synthesis (Rule 4)]
  ├── Case A (Osmotic Lockout Conflict):
  │     Foliar deficiency detected, BUT soil level is HIGH or EC > 2000 µS/cm:
  │     ► Flag NUTRIENT_LOCKOUT_CONFLICT / SALINITY_INDUCED_LOCKOUT (Severity=CRITICAL).
  │     ► FORBID adding fertilizer for this nutrient!
  │     ► Mandate "Cease Fertilizer & Flush Soil" + Gypsum amendment.
  ├── Case B (Multimodal Convergence):
  │     Foliar deficiency detected AND soil level is LOW:
  │     ► Generate validated fertilizer prescription (Diagnosis: "Multimodal Convergence").
  ├── Case C (Foliar Symptom Only):
  │     Foliar deficiency detected, soil normal/absent:
  │     ► Prescribe mild foliar supplement (0.5% spray).
  └── Case D (Soil Imbalances):
        ► For other deficient soil nutrients: Add targeted fertilizer prescriptions.
        ► For other excess soil nutrients or extreme pH: Add soil amendments & cessation orders.
         │
         ▼
[Stage 6: Overall Synthesis Summary]
  ├── Both Healthy? ─► Risk = "Low", Summary = "OPTIMAL & HEALTHY".
  └── Otherwise ────► Risk = "Moderate" or "High", compile consolidated advisory.
```

---

## 5. Test Suite & Verification Criteria (`test_integration.py`)

The existing automated test suite `test_integration.py` contains 10 rigorous unit and integration tests verifying all constraints:

| Test Method | Objective / Scenario | Mock Inputs | Key Assertions | Acceptance Threshold |
|---|---|---|---|---|
| `test_01_knowledge_base_integrity` | Verify KB loading & integrity | `fertilizer_knowledge_base.csv` | `df_kb is not None`<br>`len(df_kb) == 122`<br>Crops == `{Guava, Papaya, Brinjal, Cumin, Castor}` | Exact 122 records; all 5 crops present |
| `test_02_xgboost_models_schemas` | Verify XGBoost model feature counts | `xgb_soil_health_best.joblib`<br>`xgb_fertilizer_recommendation_best.joblib` | Model 1: `len(features) == 23`<br>Model 2: `len(features) == 55`<br>Model 2 labels: `len == 9` | Exact feature counts matching serialized metadata |
| `test_03_healthy_leaf_and_healthy_soil` | Full Multimodal Alignment (All Healthy) | Crop: Guava<br>CNN: `Guava_Healthy` (98.2%)<br>Soil: `Healthy` (95%)<br>Readings: N=330, P=30, K=280, pH=7.2 | `overall_risk_level == 'Low'`<br>`len(fertilizer_prescriptions) == 0`<br>`len(plant_protection_advisory) == 0`<br>`"OPTIMAL & HEALTHY" in agronomic_summary` | Zero fertilizer; zero pesticide; Low risk |
| `test_04_biotic_disease_strictly_no_fertilizer` | Biotic Disease Segregation (Rule 3) | Crop: Guava<br>CNN: `Guava_anthrecnose` (92.5%)<br>Soil: `Healthy` (91%)<br>Readings: pH=7.1, EC=1100, N=320 | `overall_risk_level == 'High'`<br>`len(plant_protection_advisory) > 0`<br>`len(fertilizer_prescriptions) == 0`<br>`"Copper" in advisory` | Strict zero fertilizer recommendation |
| `test_05_nutritional_foliar_deficiency_convergence` | Multimodal Deficiency Convergence | Crop: Guava<br>CNN: `Guava_Nitrogen` (89.0%)<br>Soil: `Healthy` (75%)<br>Readings: N=180 (<250), P=30, K=280 | `len(fertilizer_prescriptions) > 0`<br>`Nutrient == 'Nitrogen'`<br>`"Multimodal Convergence" in Diagnosis_Type`<br>`"Urea" in Recommended_Fertilizer` | Prescribes Urea dosage from KB |
| `test_06_conflict_resolution_nutrient_lockout` | Nutrient Lockout & Salinity Conflict | Crop: Brinjal<br>CNN: `Brinjal_Nitrogen` (91.0%)<br>Soil: `Unhealthy` (93%)<br>Readings: N=650 (>500), EC=2300 (>2000), pH=8.6 | `NUTRIENT_LOCKOUT_CONFLICT in warnings`<br>`Nutrient == 'Nitrogen' NOT in fertilizer_prescriptions`<br>`"Nitrogen Toxicity" or "Salinity" in amendments` | Fertilizer strictly blocked; gypsum flushing prescribed |
| `test_07_crop_mismatch_detection` | Crop Mismatch Guardrail | Crop: Guava<br>CNN: `Brinjal_Leaf_curl` (95.0%) | `CROP_MISMATCH in warnings` | High-severity warning generated |
| `test_08_low_confidence_detection` | Low-Confidence Guardrail | Crop: Papaya<br>CNN: `Papaya_Healthy` (48.5%) | `LOW_CONFIDENCE_CNN in warnings` | Confidence < 60.0% triggers alert |
| `test_09_missing_inputs_modes` | Leaf-Only and Soil-Only Modes | 9a: Cumin, CNN only (`Cumin_Powdery_Mildew`)<br>9b: Castor, Soil only (P=80, EC=2400) | 9a: `leaf=True, soil=False`, plant protection generated<br>9b: `leaf=False, soil=True`, soil amendments generated | Graceful execution without crash |
| `test_10_unverified_sample_pairing_guardrail` | Unverified Sample Pairing Guardrail | Crop: Guava<br>`is_paired_sample=False` | `UNVERIFIED_SAMPLE_PAIRING in warnings` | Decoupled evaluation advisory flagged |

---

## 6. Features Discovered & Edge Cases

### 6.1 Features Discovered
| # | Category | Feature | Description | Inputs | Outputs | Error Behavior | Discovered Via |
|---|---|---|---|---|---|---|---|
| F1 | Knowledge Base | 122 Crop Diagnostic Rules | Tabular database of validated agronomic diagnostic and treatment rules | Crop, condition, parameter, level | Rule record (chemical, dosage, advisory) | Empty list if condition or crop not found | `fertilizer_knowledge_base.csv` |
| F2 | Knowledge Base | Crop Record Filtering | Case-insensitive filter of rules for specified crop | Crop name string | DataFrame of crop-specific rules | Returns empty DataFrame for unknown crop | `recommendation_engine.py:48-53` |
| F3 | Knowledge Base | Prescription Query | Substring search across `Leaf Disease / Condition` and `Affected Parameter` | Crop, condition/param, optional level | List of matching prescription dicts | Returns `[]` if no substring match | `recommendation_engine.py:55-92` |
| F4 | Knowledge Base | Soil Threshold Evaluation | Compares quantitative soil sensors against crop benchmarks | Crop, soil readings dict | List of diagnosed imbalances (status, level, action) | Ignores NaN/unmapped sensors; falls back to Guava | `recommendation_engine.py:94-243` |
| F5 | ML Inference | XGBoost Soil Health Classifier | Predicts binary soil status (0=Unhealthy, 1=Healthy) with 23 features | Crop, soil readings dict | `Status`, `Class`, `P_Healthy`, `Confidence`, `Top_SHAP_Features` | Catches exceptions, returns error dict | `integration.py:291-408` |
| F6 | ML Inference | Soil Sensor Default Imputation | Imputes missing sensor values using empirical training medians | Partial soil sensor dict | Fully populated 23-feature DataFrame | None (safely imputes defaults) | `integration.py:328-364` |
| F7 | ML Inference | Local SHAP Feature Attribution | Computes TreeExplainer SHAP impacts identifying primary stress drivers | Preprocessed 23-feature row | Top 6 features with direction and magnitude | Catches SHAP error, returns error entry | `integration.py:383-400` |
| F8 | ML Inference | XGBoost Fertilizer Classifier | Predicts 9 standardized agronomic intervention classes | Crop, type, parameter, level | `predicted_class`, `confidence`, `top_3_predictions` | Returns error dict if model unloaded | `recommendation_engine.py:246-347` |
| F9 | ML Inference | Parameter Harmonization | Normalizes raw parameter strings into 17 standardized tokens | Raw parameter string | Standardized string token | Fallback to original string | `recommendation_engine.py:276-297` |
| F10 | Vision Inference | CNN Leaf Disease Classification | Multi-crop classification across 40 leaf conditions | Image file path, numpy array, or PIL Image | `predicted_class`, `confidence`, `top_3_predictions`, `gradcam` | Raises RuntimeError if no model checkpoint found | `integration.py:40-227` |
| F11 | Vision XAI | Grad-CAM Heatmap Generation | Generates visual attention saliency map of disease lesions | Image tensor, display image, predicted class index | Dict with `heatmap_max`, `overlaid_b64`, `overlaid_array` | Fallback to Laplacian saliency if graph frozen | `integration.py:229-289` |
| F12 | Decision Engine | Multimodal Synthesis Controller | Complete multimodal integration pipeline combining vision + soil | Crop, image, soil readings, paired flag, sample_id | Consolidated multimodal diagnostic report | Catches errors per modality, flags missing data | `integration.py:430-496` |
| F13 | Safety Guardrail | Crop Mismatch Guardrail | Compares user-selected crop against CNN prediction prefix | Selected crop, predicted class | `CROP_MISMATCH` high-severity warning | Flags warning if mismatch detected | `recommendation_engine.py:423-430` |
| F14 | Safety Guardrail | Low Confidence Detection | Flags CNN predictions with confidence below 60.0% | Predicted probability | `LOW_CONFIDENCE_CNN` warning | Informs user to verify with Grad-CAM | `recommendation_engine.py:432-438` |
| F15 | Safety Guardrail | Biotic Segregation Guardrail | Prevents foliar disease predictions from generating fertilizers | Visual disease etiology | Plant protection advisory only; fertilizer blocked | Strictly zero fertilizer if purely biotic | `recommendation_engine.py:453-479` |
| F16 | Safety Guardrail | Nutrient Lockout Conflict | Detects foliar deficiency when soil has toxic excess | Foliar nutritional symptom, soil reading | `NUTRIENT_LOCKOUT_CONFLICT`, fertilizer blocked | Mandates cessation and irrigation flush | `recommendation_engine.py:527-542` |
| F17 | Safety Guardrail | Salinity Lockout Conflict | Detects foliar deficiency when soil EC > 2000 µS/cm | Foliar symptom, EC measurement | `SALINITY_INDUCED_LOCKOUT`, gypsum flushing | Blocks fertilizer, prescribes gypsum | `recommendation_engine.py:543-555` |
| F18 | Safety Guardrail | Sample Pairing Guardrail | Evaluates unlinked leaf and soil samples independently | `is_paired_sample` boolean flag | `UNVERIFIED_SAMPLE_PAIRING` advisory | Decouples causal reasoning | `recommendation_engine.py:402-408` |
| F19 | Safety Guardrail | Missing Inputs Guardrail | Flags requests lacking both leaf image and soil data | None / empty inputs | `MISSING_INPUTS` warning, Risk = "Unknown" | Returns early with abort verdict | `recommendation_engine.py:391-400` |
| F20 | Decision Engine | Multimodal Convergence | Confirms foliar deficiency with verified soil deficit | Foliar symptom + soil deficit | Prescribes specific fertilizer dosage from KB | Flags "Multimodal Convergence" | `recommendation_engine.py:556-565` |

### 6.2 Edge Cases Discovered
| # | Feature | Input / Scenario | Observed Behavior | Agronomic / Technical Implication |
|---|---|---|---|---|
| E1 | `query_prescription` | CNN predicts `Guava_anthrecnose` (spelled with `e`) | Substring search fails against CSV `Anthracnose` (spelled with `a`); triggers fallback to Model 3 | CNN class names contain minor spelling discrepancies that bypass exact KB matching unless normalized |
| E2 | `query_prescription` | CNN predicts `Castor_Alternia Leaf Blight` | Fails against CSV `Alternaria Leaf Blight`; triggers Model 3 fallback | Typo in label encoding (`Alternia` vs `Alternaria`) causes fallback |
| E3 | `query_prescription` | CNN predicts `Castor_Peast_disease` | Fails against CSV insect names (`Semilooper`, `Capsule Borer`); triggers Model 3 fallback | Typo in label encoding (`Peast` vs `Pest`) causes fallback |
| E4 | `evaluate_nutrient_thresholds` | User requests crop `Brinjal` with Phosphorus = `28 mg/kg` | Engine treats as `Optimal` because `threshold_benchmarks` defines Brinjal P as `(10.0, 60.0)` | **CRITICAL DISCREPANCY**: In CSV row 65, Brinjal P deficiency is `<150 mg/kg`. Brinjal P/K benchmarks in `recommendation_engine.py` were mistakenly assigned Guava values! |
| E5 | `evaluate_nutrient_thresholds` | User inputs unknown crop name (e.g. `Tomato` or `Mango`) | Engine silently falls back to `threshold_benchmarks["Guava"]` | REST API must validate crop input against enum `['Guava', 'Papaya', 'Brinjal', 'Cumin', 'Castor']` (HTTP 422) |
| E6 | `generate_gradcam` | SavedModel or TFLite model loaded (graph layers frozen) | `last_conv_layer_name` is None; activates Laplacian saliency filter | Gradient-based Grad-CAM works on Keras H5; fallback to high-fidelity Laplacian saliency on SavedModel |
| E7 | `generate_gradcam` | Returns dict with `overlaid_array` (numpy ndarray) | Direct JSON serialization via `json.dumps()` or FastAPI Pydantic response fails with `TypeError` | In REST API, `overlaid_array` must be omitted or excluded; only `overlaid_b64` string should be returned |
| E8 | `preprocess_soil_input` | Mobile client sends only 4 soil parameters (`pH`, `Conductivity`, `Nitrogen`, `Phosphorus`) | Safely imputes remaining 15 sensor parameters using training medians | Enables lightweight mobile input forms without requiring all 19 lab measurements |
| E9 | `process_sample` | Step 3 Model 3 prediction in `integration.py:480` | Hardcoded call: `fert_ml.predict(crop, "Abiotic", "Nitrogen", "Low")` | In REST API, precision fertilizer recommendation must dynamically accept condition, parameter, and level |
| E10 | `DecisionEngine.synthesize` | Leaf image and soil data both omitted | Returns `verdict` with `warnings_and_conflicts: [MISSING_INPUTS]`, `overall_risk_level: "Unknown"` | In REST API, endpoint should reject empty payloads with HTTP 400 Bad Request |

---

## 7. Discrepancies, Technical Debt & REST API Migration Considerations

### 7.1 Key Agronomic Discrepancies
1. **Brinjal Threshold Benchmark Inversion:**
   - In `fertilizer_knowledge_base.csv`:
     - Row 65: Brinjal Phosphorus Deficiency `<150 mg/kg`, Excess `>800 mg/kg`.
     - Row 67: Brinjal Potassium Deficiency `<10 mg/kg`, Excess `>60 mg/kg`.
   - In `recommendation_engine.py` lines 143-151:
     - Brinjal is set to: `"Phosphorus": (10.0, 60.0, "mg/kg")` and `"Potassium": (150.0, 800.0, "mg/kg")`.
     - *Root cause:* The developer copied Guava/Papaya thresholds into Brinjal instead of Cumin/Castor thresholds.
     - *Fix required in backend:* Update `threshold_benchmarks["Brinjal"]` to `"Phosphorus": (150.0, 800.0, "mg/kg")` and `"Potassium": (10.0, 60.0, "mg/kg")`.

2. **CNN Label vs Knowledge Base Spelling Differences:**
   The 40 CNN classes in `results/preprocessed_data_efficient/label_encoding.json` contain historical dataset spelling errors:
   - `Guava_anthrecnose` -> CSV has `Anthracnose`
   - `Castor_Alternia Leaf Blight` -> CSV has `Alternaria Leaf Blight`
   - `Castor_Cercospera Leaf Spot` -> CSV has `Cercospora Leaf Spot`
   - `Castor_Peast_disease` -> CSV has `Semilooper`, `Capsule Borer`, `Leaf Miner`
   - `Cumin_Alternatia Blight` -> CSV has `Alternaria Blight (Kaliyo)`
   - `Papaya_Anthracnose _ Cercospora` -> CSV has `Anthracnose` and `Cercospora`
   - `Papaya_magnesiuam` / `Brinjal_Magnessium` -> CSV has `Magnesium`
   - `Guava_pottasium` / `Brinjal_Pottasium` / `Papaya_Pottasium` -> CSV has `Potassium`
   
   *Recommendation for REST API:* Implement a normalization lookup table mapping CNN class names to sanitized agronomic disease strings before querying the knowledge base. This ensures 100% direct hit rate on the 122 validated rules rather than falling back to Model 3 generic prescriptions.

### 7.2 FastAPI Migration & Serialization Requirements
When wrapping `integration.py` into FastAPI REST endpoints:

1. **Numpy to Python Native Type Conversion:**
   - FastAPI / Pydantic v2 serializes Python standard types (`int`, `float`, `str`, `list`, `dict`), but raw `np.float32`, `np.int64`, and `np.ndarray` will fail.
   - Specifically, `cnn_result["gradcam"]["overlaid_array"]` is a large numpy array. The REST API must remove `overlaid_array` and return only `overlaid_b64` (the base64 PNG string).
   - In `cnn_result["probabilities"]`, ensure `.tolist()` is used (already present in `integration.py:225`).

2. **Endpoint Architecture & Decoupling:**
   To satisfy R3 of the Original Request, four distinct endpoints must be exposed:
   - `POST /api/v1/diagnose/leaf` (Multipart: image file + crop enum) -> Returns leaf disease classification, top-3 candidates, confidence, and Grad-CAM base64.
   - `POST /api/v1/diagnose/soil` (JSON: crop enum + soil sensor dict) -> Returns binary soil health, P(Healthy), and top SHAP features.
   - `POST /api/v1/recommend/fertilizer` (JSON: crop, condition_type, affected_param, param_level) -> Returns Model 3 intervention class, top-3, and KB prescriptions.
   - `POST /api/v1/diagnose/unified` (Multipart: image file optional + JSON soil readings optional + crop + paired flag) -> Runs complete multimodal decision synthesis.

3. **Input Validation (Pydantic Models):**
   - Crop must be constrained to `Enum`: `["Guava", "Papaya", "Brinjal", "Cumin", "Castor"]`. Invalid crop names must return HTTP 422 with a descriptive error.
   - Image uploads must validate MIME types (`image/jpeg`, `image/png`, `image/webp`). Corrupt or non-image uploads must return HTTP 400 Bad Request.
   - Soil input parameters should allow partial dictionaries; backend will apply `default_sensor_medians` gracefully.

---

## 8. Summary of Findings for Development Workstreams

1. **FastAPI Workstream:**
   - Copy `fertilizer_knowledge_base.csv`, `recommendation_engine.py`, `integration.py`, and the `models/` directory into `crop_diagnostic_app/backend/`.
   - Fix the Brinjal P/K threshold inversion in `recommendation_engine.py`.
   - Strip `overlaid_array` from the Grad-CAM response.
   - Add a disease name normalizer for CNN labels.
   - Expose the 4 REST endpoints with Pydantic request/response schemas.

2. **Flutter Mobile Workstream:**
   - Provide crop selector with the 5 exact names (`Guava`, `Papaya`, `Brinjal`, `Cumin`, `Castor`).
   - Soil parameter form can offer quick inputs for primary nutrients (N, P, K, pH, EC) without forcing the user to enter all 19 obscure spectral indices (backend imputes medians).
   - Display the three recommendation buckets clearly:
     - Plant Protection (Red/Orange alert for Biotic pathogens).
     - Fertilizer Prescriptions (Green/Blue cards for nutrient corrections).
     - Soil Amendments & Flushing (Yellow/Amber cards for salinity/alkalinity).
   - Render Grad-CAM overlays directly from the returned Base64 PNG string.

3. **Testing Workstream:**
   - Adapt `test_integration.py`'s 10 test scenarios into automated pytest API endpoint tests.
   - Verify that test assertions match: Low risk for healthy pairs, plant protection only for biotic diseases, urea for nitrogen deficiency, and gypsum flushing for salinity conflicts.
