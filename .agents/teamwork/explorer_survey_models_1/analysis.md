# Technical Survey: Machine Learning Models & Knowledge Base Assets

**Date:** 2026-11-02  
**Author:** ML Model Explorer Subagent  
**Target Project:** Multimodal Crop Leaf Disease Detection, Soil Health Assessment, and Precision Fertilizer Recommendation System (`d:\cnn_model`)

---

## 1. Executive Summary

This survey provides an exhaustive technical analysis of all pre-trained machine learning models, serialized artifacts, feature schemas, class mappings, agronomic rules, and runtime environments present in `d:\cnn_model`.

The repository contains three primary machine learning models and one expert knowledge base:
1. **Leaf Disease Vision Model (Model 1):** 40-class multi-crop image classifier. Two primary variants are provided:
   - **EfficientNetB0 SavedModel (`models/efficientnetb0/efficientnetb0_final_savedmodel`)**: Input shape `(256, 256, 3)` RGB, test accuracy **96.86%**, weighted F1 **96.86%**.
   - **Custom Deep ResCNN Baseline (`models/cnn/cnn_baseline.h5`)**: Input shape `(224, 224, 3)` RGB, test accuracy **96.40%**, weighted F1 **96.46%**.
   - **Edge Deployment TFLite (`models/tflite/model_quantized.tflite`)**: Input shape `(224, 224, 3)`, 4.71 MB, ~90% accuracy.
2. **Soil Health XGBoost Classifier (Model 2):** `models/xgb_soil_health_best.joblib` (accompanied by native `xgb_soil_health_best.json`).
   - Standalone `XGBClassifier` with **23 input features** (19 physicochemical/spectral + 4 one-hot crop indicators).
   - Target: `Soil_Status_Binary` (0 = Unhealthy, 1 = Healthy), test accuracy **90.6% – 91.8%**, ROC-AUC **0.9525**.
3. **Precision Fertilizer Recommendation XGBoost Engine (Model 3):** `models/xgb_fertilizer_recommendation_best.joblib` (accompanied by native `xgb_fertilizer_recommendation_best.json`).
   - Standalone `XGBClassifier` with **55 input features** (one-hot encoded crop, disorder type, physiological parameters, severity levels, and interaction terms).
   - Target: **9 intervention classes**, 5-fold CV accuracy **96.01%**, ROC-AUC **0.9986**.
4. **Agronomic Knowledge Base:** `fertilizer_knowledge_base.csv` containing **122 validated crop diagnostic and recovery rules** covering 5 target crops: **Brinjal, Castor, Cumin, Guava, and Papaya**.

All models are trained, evaluated, and ready for production deployment. **No model retraining or weight modification is required.**

---

## 2. Leaf Disease CNN Models

### 2.1 Model Artifacts Comparison

| Attribute | EfficientNetB0 SavedModel (Recommended) | Custom CNN Baseline (`.h5`) | Quantized TFLite |
| :--- | :--- | :--- | :--- |
| **Artifact Path** | `models/efficientnetb0/efficientnetb0_final_savedmodel/` | `models/cnn/cnn_baseline.h5` | `models/tflite/model_quantized.tflite` |
| **Format** | TensorFlow SavedModel protobuf (`saved_model.pb`) | Keras HDF5 (`.h5`) | FlatBuffers (`.tflite`) |
| **File Size / Footprint** | ~19 MB total | 66.9 MB (66,904,456 bytes) | 4.71 MB (4,935,856 bytes) |
| **Input Dimensions** | `(256, 256, 3)` | `(224, 224, 3)` | `(224, 224, 3)` |
| **Color Channels** | RGB | RGB | RGB |
| **Pixel Normalization** | Float32 scaled to `[0.0, 1.0]` (division by 255.0) | Float32 scaled to `[0.0, 1.0]` (division by 255.0) | Float32 or INT8 in `[0, 1]` |
| **Output Tensor Shape** | `(batch_size, 40)` | `(batch_size, 40)` | `(1, 40)` |
| **Output Activation** | Softmax | Softmax | Softmax |
| **Total Parameters** | 4,420,683 (2,406,072 trainable) | ~17.5M parameters | Quantized weights |
| **Test Accuracy** | **96.86%** | **96.40%** | **~90.0%** |
| **Weighted F1 Score** | **0.9686** | **0.9646** | ~0.895 |
| **Keras 3 Compatibility** | Native (loads cleanly via `tf.saved_model.load`) | Requires custom object mappings | Native via `tflite_runtime` / `tf.lite` |
| **XAI Support** | Saliency / Feature map approximation | Direct Grad-CAM on last Conv2D | Empirical gradient saliency |

### 2.2 Architectural Details (EfficientNetB0)

The primary vision model (`efficientnetb0_final_savedmodel`) is a two-phase transfer learning architecture:
- **Base Network:** Pretrained EfficientNetB0 on ImageNet (`include_top=False`).
- **Classification Head:**
  ```python
  GlobalAveragePooling2D()
  BatchNormalization(name='head_batch_norm')
  Dense(256, activation='relu', name='dense_head_1')
  Dropout(0.4, name='dropout_head_1')
  Dense(128, activation='relu', name='dense_head_2')
  Dropout(0.2, name='dropout_head_2')
  Dense(40, activation='softmax', name='predictions')
  ```
- **Training Strategy:** Phase 1 (25 epochs with frozen base, learning rate `1e-4`), Phase 2 (20 epochs fine-tuning top 50 layers with label smoothing `0.05`).

### 2.3 Image Preprocessing Pipeline

Incoming images (whether from camera capture or file upload) must follow this preprocessing pipeline:
1. **Format Handling:** Convert image input (Base64 string, byte stream, PIL Image, or OpenCV BGR) to an RGB NumPy array.
2. **Channel Format:** RGB (if read with OpenCV `cv2.imread`, convert via `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`).
3. **Resizing:** Resize to `(256, 256)` for EfficientNetB0 (`cv2.resize(img_rgb, (256, 256))`).
4. **Data Type & Range:** Convert to `float32` and scale by `1.0 / 255.0` so pixel intensities lie strictly within `[0.0, 1.0]`.
5. **Batch Dimension:** Expand dimensions to `(1, 256, 256, 3)`.

### 2.4 Complete 40-Class Mapping Partitioned by Crop

The 40 classes correspond to 5 target crops: **Brinjal (10), Castor (7), Cumin (5), Guava (9), and Papaya (9)**.  
The exact class indices defined in `results/preprocessed_data_efficient/label_encoding.json` and `models/efficientnetb0/efficientnetb0_metadata.json` are:

| Class Index | Class Name | Crop | Category | Pathogen / Condition |
| :---: | :--- | :--- | :--- | :--- |
| **0** | `Brinjal_Healthy` | Brinjal | Optimal | Healthy foliage |
| **1** | `Brinjal_Early_Leaf_spot` | Brinjal | Biotic | Fungal (*Cercospora melongenae*) |
| **2** | `Brinjal_Eggplant Wilt Disease` | Brinjal | Biotic | Bacterial/Fungal (*Ralstonia* / *Fusarium*) |
| **3** | `Brinjal_Leaf_curl` | Brinjal | Biotic | Viral (*Begomovirus*, whitefly vector) |
| **4** | `Brinjal_Little_leaf` | Brinjal | Biotic | Phytoplasma (leafhopper vector) |
| **5** | `Brinjal_Magnessium` | Brinjal | Abiotic | Magnesium deficiency (interveinal chlorosis) |
| **6** | `Brinjal_Mosaic` | Brinjal | Biotic | Viral (Cucumber mosaic virus / TMV) |
| **7** | `Brinjal_Nitrogen` | Brinjal | Abiotic | Nitrogen deficiency (generalized chlorosis) |
| **8** | `Brinjal_pest_damage` | Brinjal | Biotic | Insect infestation (shoot/fruit borer, mites) |
| **9** | `Brinjal_Pottasium` | Brinjal | Abiotic | Potassium deficiency (marginal scorch) |
| **10** | `Castor_Healthy` | Castor | Optimal | Healthy foliage |
| **11** | `Castor_Alternia Leaf Blight` | Castor | Biotic | Fungal (*Alternaria ricini*) |
| **12** | `Castor_Bacterial Leaf Blight` | Castor | Biotic | Bacterial (*Xanthomonas campestris pv. ricini*) |
| **13** | `Castor_Cercospera Leaf Spot` | Castor | Biotic | Fungal (*Cercospora ricinella*) |
| **14** | `Castor_Peast_disease` | Castor | Biotic | Pest/insect damage (capsule borer, semilooper) |
| **15** | `Castor_Pottassium` | Castor | Abiotic | Potassium deficiency |
| **16** | `Castor_Wilt` | Castor | Biotic | Fungal wilt (*Fusarium oxysporum f. sp. ricini*) |
| **17** | `Cumin_Healthy` | Cumin | Optimal | Healthy foliage |
| **18** | `Cumin_Alternatia Blight` | Cumin | Biotic | Fungal blight (*Alternaria burnsii*) |
| **19** | `Cumin_insect_infection` | Cumin | Biotic | Insect/aphid infestation (*Aphis gossypii*) |
| **20** | `Cumin_Powdery_Mildew` | Cumin | Biotic | Fungal mildew (*Erysiphe polygoni*) |
| **21** | `Cumin_Wilt` | Cumin | Biotic | Fungal wilt (*Fusarium oxysporum f. sp. cumini*) |
| **22** | `Guava_Healthy` | Guava | Optimal | Healthy foliage |
| **23** | `Guava_algal_leaf_spot` | Guava | Biotic | Algal rust (*Cephaleuros virescens*) |
| **24** | `Guava_anthrecnose` | Guava | Biotic | Fungal (*Colletotrichum gloeosporioides*) |
| **25** | `Guava_Fungal infection` | Guava | Biotic | General fungal foliar infection |
| **26** | `Guava_Magnesium` | Guava | Abiotic | Magnesium deficiency |
| **27** | `Guava_Nitrogen` | Guava | Abiotic | Nitrogen deficiency |
| **28** | `Guava_phosphorus` | Guava | Abiotic | Phosphorus deficiency (purpling of leaves) |
| **29** | `Guava_pottasium` | Guava | Abiotic | Potassium deficiency |
| **30** | `Guava_Rust_fungal` | Guava | Biotic | Fungal rust (*Puccinia psidii*) |
| **31** | `Papaya_Healthy` | Papaya | Optimal | Healthy foliage |
| **32** | `Papaya_Anthracnose _ Cercospora` | Papaya | Biotic | Fungal complex (*Colletotrichum* & *Cercospora*) |
| **33** | `Papaya_Bacterial Leaf Spot` | Papaya | Biotic | Bacterial (*Pseudomonas caricae*) |
| **34** | `Papaya_blackspot` | Papaya | Biotic | Fungal black spot (*Asperisporium caricae*) |
| **35** | `Papaya_Leaf_curl_viral_diseases`| Papaya | Biotic | Viral leaf curl (*Papaya leaf curl virus*) |
| **36** | `Papaya_magnesiuam` | Papaya | Abiotic | Magnesium deficiency |
| **37** | `Papaya_Mosaic` | Papaya | Biotic | Viral (*Papaya mosaic virus*) |
| **38** | `Papaya_Nitrogen` | Papaya | Abiotic | Nitrogen deficiency |
| **39** | `Papaya_Pottasium` | Papaya | Abiotic | Potassium deficiency |

---

## 3. Soil Health XGBoost Model (Model 1)

### 3.1 Model Artifacts & Specifications

- **Serialized Files:**
  - `models/xgb_soil_health_best.joblib` (190,247 bytes)
  - `models/xgb_soil_health_best.json` (202,061 bytes)
  - `models/xgb_soil_health_best.pkl` (190,247 bytes)
  - Feature Schema: `models/soil_model_features.json` (379 bytes)
- **Object Type:** Standalone `xgboost.sklearn.XGBClassifier` (verified: **NOT** wrapped in a `Pipeline`).
- **Internal Booster Parameters:**
  - Objective: `binary:logistic`
  - Number of Trees (`num_trees`): 150
  - Base Score: 0.4517491
  - Number of Features: 23
  - XGBoost Version in Serialized JSON: 3.0.2

### 3.2 Target Label Encoding & Thresholds

- **Target Variable:** `Soil_Status_Binary`
  - **`0` = Unhealthy** (1,137 training samples in `Final_soil_new_clean_data_updated_modified (1).csv`)
  - **`1` = Healthy** (936 training samples)
- **Decision Threshold:** `0.50`
  - If $P(\text{Healthy}) \ge 0.50 \implies \text{Class} = 1\ (\text{Healthy})$
  - If $P(\text{Healthy}) < 0.50 \implies \text{Class} = 0\ (\text{Unhealthy})$
  - Model Confidence is calculated as:
    $$\text{Confidence} = \begin{cases} P(\text{Healthy}) \times 100\% & \text{if Class} = 1 \\ (1.0 - P(\text{Healthy})) \times 100\% & \text{if Class} = 0 \end{cases}$$

### 3.3 Complete 23 Input Features Schema

No scikit-learn standard scaling (`StandardScaler` or `MinMaxScaler`) is applied. The model expects raw unnormalized numerical measurements in a Pandas DataFrame or 2D NumPy array with exact column ordering:

| Column # | Feature Name | Data Type | Units / Range | Agronomic Meaning & Role | Fallback Median |
| :---: | :--- | :---: | :---: | :--- | :---: |
| 1 | `pH` | `float` | 4.0 – 9.5 | Soil acidity / alkalinity | 7.2 |
| 2 | `Conductivity` | `float` | µS/cm | **Dominant predictor**; electrical conductivity / salinity | 1200.0 |
| 3 | `Nitrogen` | `float` | mg/kg | Available soil nitrogen | 320.0 |
| 4 | `Phosphorus` | `float` | mg/kg | Available soil phosphorus (Olsen P) | 28.0 |
| 5 | `Potassium` | `float` | mg/kg | Available soil potassium | 280.0 |
| 6 | `Copper` | `float` | mg/kg | Micronutrient Cu | 1.2 |
| 7 | `Ferrous` | `float` | mg/kg | Available iron (Fe) | 12.0 |
| 8 | `Manganese` | `float` | mg/kg | Micronutrient Mn | 8.5 |
| 9 | `Sulphur` | `float` | mg/kg | Available sulphur (S) | 18.0 |
| 10 | `Zinc` | `float` | mg/kg | Available zinc (Zn) | 1.8 |
| 11 | `LAI` | `float` | 0.5 – 6.0 | Leaf Area Index | 2.4 |
| 12 | `TII` | `float` | 10.0 – 60.0 | Thermal Infrared Index | 35.0 |
| 13 | `ARI` | `float` | 0.01 – 0.50 | Anthocyanin Reflectance Index | 0.12 |
| 14 | `RBI` | `float` | 0.20 – 1.80 | Red/Blue Reflectance Index | 0.85 |
| 15 | `CRI` | `float` | 0.50 – 3.00 | Carotenoid Reflectance Index | 1.4 |
| 16 | `FAI` | `float` | 0.10 – 1.50 | Foliar Absorption Index | 0.65 |
| 17 | `MRI` | `float` | 0.30 – 2.50 | Moisture Reflectance Index | 1.1 |
| 18 | `HCI` | `float` | 0.40 – 3.00 | Hydrocarbon / Chlorophyll Index | 1.5 |
| 19 | `C/N_Ratio` | `float` | 5.0 – 30.0 | Carbon-to-Nitrogen organic ratio | 12.5 |
| 20 | `Crop_Name_Castor` | `int` | 0 or 1 | One-hot crop indicator | 0 |
| 21 | `Crop_Name_Cumin` | `int` | 0 or 1 | One-hot crop indicator | 0 |
| 22 | `Crop_Name_Guava` | `int` | 0 or 1 | One-hot crop indicator | 0 |
| 23 | `Crop_Name_Papaya` | `int` | 0 or 1 | One-hot crop indicator | 0 |

*Note on Crop Encoding:* The baseline category is **Brinjal**. When evaluating Brinjal, all four indicator columns (`Crop_Name_Castor`, `Crop_Name_Cumin`, `Crop_Name_Guava`, `Crop_Name_Papaya`) are set to `0`.

### 3.4 Dominant Predictors & SHAP Dependence

SHAP TreeExplainer analysis from Notebook 14 establishes:
1. **Conductivity (Salinity) is the single most critical factor** (mean absolute SHAP = 3.01).
   - Below 2,000 µS/cm: Imparts large positive log-odds (+4.5) toward Healthy.
   - Above 2,200 µS/cm: Shows a sharp non-linear cliff dropping into negative territory (-2.0 to -4.5 log-odds).
2. **pH:** Optimal neutral-to-slightly-alkaline range `[7.0, 7.6]` yields the highest probability of healthy soil.
3. **Potassium:** Values $> 230\ \text{mg/kg}$ provide positive contributions peaking around $245\ \text{mg/kg}$.

---

## 4. Precision Fertilizer Recommendation XGBoost Model (Model 2)

### 4.1 Model Artifacts & Specifications

- **Serialized Files:**
  - `models/xgb_fertilizer_recommendation_best.joblib` (892,231 bytes)
  - `models/xgb_fertilizer_recommendation_best.json` (810,897 bytes)
  - `models/xgb_fertilizer_recommendation_best.pkl` (892,231 bytes)
  - Feature Schema: `models/fertilizer_model_features.json` (1,751 bytes)
  - Label Mapping: `models/fertilizer_label_mapping.json` (439 bytes)
  - Prescriptions Lookup: `models/fertilizer_prescriptions_lookup.json` (6,463 bytes)
- **Object Type:** Standalone `xgboost.sklearn.XGBClassifier` (verified: **NOT** wrapped in a `Pipeline`).
- **Internal Booster Parameters:**
  - Objective: `multi:softprob`
  - Number of Classes (`num_class`): 9
  - Number of Trees (`num_trees`): 900 (100 boosting iterations $\times$ 9 classes)
  - Number of Features: 55
  - Base Score: 0.5
  - XGBoost Version in Serialized JSON: 3.0.2

### 4.2 Target Intervention Classes

The model classifies inputs into 9 standardized agronomic interventions:

| Class ID | Target Intervention Class Name | Typical Formulations / Treatments |
| :---: | :--- | :--- |
| **0** | `Bio_Control_Organic_Care (Trichoderma/FYM)` | *Trichoderma viride*, FYM compost, Jeevamrut drenching |
| **1** | `Chemical_Fungicide (Mancozeb/Copper)` | Copper Oxychloride, Mancozeb, Azoxystrobin, Carbendazim |
| **2** | `Micronutrient_Supplement (Zn/Fe/B/S/Mg)` | Zinc Sulphate, Ferrous Sulphate, Borax, Elemental Sulphur |
| **3** | `Nitrogenous_Fertilizer (Urea)` | Urea, Ammonium Sulphate foliar / soil application |
| **4** | `No_Chemical_Fertilizer (Toxicity/Flushing)` | **Mandatory cessation of fertilizer**, gypsum flush, leaching |
| **5** | `Phosphatic_Fertilizer (SSP/DAP)` | Single Super Phosphate (SSP), Diammonium Phosphate (DAP) |
| **6** | `Potassic_Fertilizer (MOP/SOP)` | Muriate of Potash (MOP), Sulphate of Potash (SOP) |
| **7** | `Soil_Amendment (Gypsum/Lime)` | Agricultural Gypsum (for alkaline/saline), Lime (for acidic) |
| **8** | `Targeted_Insecticide (Pest/Vector)` | Imidacloprid, Dimethoate, Acetamiprid, Thiamethoxam |

### 4.3 Feature Construction & Complete 55-Feature Schema

Model 2 operates on 55 one-hot encoded binary features (all values `0` or `1`). Incoming queries are constructed from:
- Crop identity (`Crop_Brinjal`, `Crop_Castor`, etc.)
- Disorder type (`Type_Abiotic` vs `Type_Biotic`)
- Standardized affected parameter (`Param_Clean_<parameter>`)
- Parameter severity level (`Parameter Level (Low/High)_<level>`)
- Interaction term (`Param_x_Level_<parameter>_<level>`)

The exact list of 55 features in required order:

```json
[
  "Crop_Brinjal", "Crop_Castor", "Crop_Cumin", "Crop_Guava", "Crop_Papaya",
  "Type_Abiotic", "Type_Biotic",
  "Param_Clean_Bacteria", "Param_Clean_Boron", "Param_Clean_Fungus",
  "Param_Clean_Humidity", "Param_Clean_Iron", "Param_Clean_Magnesium",
  "Param_Clean_Nitrogen", "Param_Clean_Pest_Insect", "Param_Clean_Phosphorus",
  "Param_Clean_Potassium", "Param_Clean_Salinity_EC_Cl", "Param_Clean_Soil_Moisture",
  "Param_Clean_Sulphur", "Param_Clean_Virus", "Param_Clean_Weather_Stress",
  "Param_Clean_Zinc", "Param_Clean_pH",
  "Parameter Level (Low/High)_High", "Parameter Level (Low/High)_Low", "Parameter Level (Low/High)_Mod",
  "Param_x_Level_Bacteria_High", "Param_x_Level_Boron_High", "Param_x_Level_Boron_Low",
  "Param_x_Level_Fungus_High", "Param_x_Level_Humidity_High", "Param_x_Level_Iron_High",
  "Param_x_Level_Iron_Low", "Param_x_Level_Magnesium_Low", "Param_x_Level_Nitrogen_High",
  "Param_x_Level_Nitrogen_Low", "Param_x_Level_Pest_Insect_High", "Param_x_Level_Pest_Insect_Mod",
  "Param_x_Level_Phosphorus_High", "Param_x_Level_Phosphorus_Low", "Param_x_Level_Potassium_High",
  "Param_x_Level_Potassium_Low", "Param_x_Level_Salinity_EC_Cl_High", "Param_x_Level_Salinity_EC_Cl_Low",
  "Param_x_Level_Soil_Moisture_High", "Param_x_Level_Soil_Moisture_Low", "Param_x_Level_Sulphur_High",
  "Param_x_Level_Sulphur_Low", "Param_x_Level_Virus_High", "Param_x_Level_Weather_Stress_High",
  "Param_x_Level_Zinc_High", "Param_x_Level_Zinc_Low", "Param_x_Level_pH_High", "Param_x_Level_pH_Low"
]
```

### 4.4 Parameter Name Harmonization

To map diverse user inputs or disease names to the exact `Param_Clean` values, `FertilizerMLModel.clean_affected_parameter()` applies the following deterministic mapping:
- `Nitrogen` $\to$ `'Nitrogen'`
- `Phosphorus` $\to$ `'Phosphorus'`
- `Potassium` $\to$ `'Potassium'`
- `Zinc` $\to$ `'Zinc'`
- `Iron`, `Fe`, `Ferrous` $\to$ `'Iron'`
- `Sulphur`, `Sulfur` $\to$ `'Sulphur'`
- `Boron` $\to$ `'Boron'`
- `Magnesium` $\to$ `'Magnesium'`
- `EC`, `HCI`, `HCl`, `Chloride`, `Salinity` $\to$ `'Salinity_EC_Cl'`
- `pH` $\to$ `'pH'`
- `Moisture`, `Water` $\to$ `'Soil_Moisture'`
- `Humidity` $\to$ `'Humidity'`
- `Virus` $\to$ `'Virus'`
- `Fungus`, `Blight`, `Mildew`, `Rust`, `Anthracnose` $\to$ `'Fungus'`
- `Insect`, `Pest`, `Vector`, `Caterpillar`, `Borer`, `Miner` $\to$ `'Pest_Insect'`
- `Bacteria`, `Wilt` $\to$ `'Bacteria'`
- `Temperature`, `Temp`, `Cloud`, `Weather` $\to$ `'Weather_Stress'`

---

## 5. Decision-Level Integration & Agronomic Knowledge Base

### 5.1 Agronomic Knowledge Base (`fertilizer_knowledge_base.csv`)

The knowledge base provides 122 validated crop rules extracted from field trials. Key schema columns:
- `Crop`: Guava, Papaya, Brinjal, Cumin, Castor.
- `Leaf Disease / Condition`: Target pathological or nutritional condition.
- `Type`: `Biotic` or `Abiotic`.
- `Affected Parameter`: Physiological parameter name.
- `Parameter Level (Low/High)`: `Low`, `High`, `Mod`.
- `Value`: Validated threshold (e.g. `< 250 mg/kg`, `> 2000 µS/cm`, `< 5.5`).
- `Recommended Fertilizer / Pesticide`: Chemical or organic recommendation.
- `Dosage (gm or ml per liter / plant)`: Dosage specifications.
- `Farmer Advisory / Recovery Suggestion`: Practical field management advice.

### 5.2 Critical Safety Rules & Conflict Resolution

The backend service must implement the 5 core decision rules documented in `DECISION_INTEGRATION_GUIDE.md`:

1. **Rule 1: Sample Pairing Guardrail (`is_paired_sample`):**
   - If the request does not certify that the leaf photograph and the soil test originate from the exact same plant/field (`is_paired_sample == False`), the system raises `UNVERIFIED_SAMPLE_PAIRING` and evaluates leaf and soil independently.
2. **Rule 2: Soil Health $\ne$ Nutrient Deficiency:**
   - Model 2 classifies physical/fertility status (primarily salinity and soil balance). Individual quantitative sensor measurements ($N, P, K, Zn, Fe, pH, EC$) are checked against crop benchmarks to determine specific element deficiencies.
3. **Rule 3: Biotic Pathogen Segregation:**
   - **Never prescribe chemical fertilizer based solely on disease predictions.** When leaf imagery reveals fungal, bacterial, viral, or insect infection, the system generates plant protection advisories (fungicides/insecticides). Fertilizers are suppressed unless independently justified by a verified soil test deficit.
4. **Rule 4: Cross-Modal Conflict Resolution (Nutrient Lockout):**
   - If leaf imagery exhibits deficiency symptoms (e.g., leaf chlorosis from Nitrogen deficiency) but soil test measurements indicate **high/toxic nitrogen ($> 500\ \text{mg/kg}$)** or **excess salinity ($EC > 2000\ \mu\text{S/cm}$)**:
     - The engine triggers `NUTRIENT_LOCKOUT_CONFLICT` or `SALINITY_INDUCED_LOCKOUT`.
     - It **strictly suppresses fertilizer application**.
     - It prescribes: `Cease Fertilizer & Flush Soil` with agricultural gypsum and leaching irrigation.
5. **Rule 5: Crop Mismatch & Low-Confidence Filtering:**
   - If the user selects one crop (e.g., Guava) but the CNN identifies a disease belonging to another crop (e.g., `Brinjal_Leaf_curl`), it flags `CROP_MISMATCH`.
   - If CNN confidence is below $60\%$, it flags `LOW_CONFIDENCE_CNN`.

---

## 6. Runtime Compatibility & FastAPI Integration Architecture

### 6.1 Environment Overview

Inspection of `.venv` and system libraries confirms:
- **Operating System:** Windows 64-bit
- **Python Version:** 3.12.5 (`.venv/pyvenv.cfg`)
- **Installed Packages:**
  - `tensorflow`: 2.21.0
  - `keras`: 3.14.1
  - `scikit-learn`: 1.8.0
  - `pandas`: 2.3.3
  - `numpy`: 2.4.4
  - `joblib`: 1.5.3
  - `pillow`: 12.2.0
  - `opencv-python`: cv2 installed
  - `xgboost`: 3.0.2 model serialization format

### 6.2 Recommended Model Loading for FastAPI

To avoid version mismatches and serialization hazards in the FastAPI backend:

1. **Leaf Disease CNN (EfficientNetB0):**
   Use `tf.saved_model.load()` instead of `keras.models.load_model()`.  
   ```python
   import tensorflow as tf
   saved_model_dir = "models/efficientnetb0/efficientnetb0_final_savedmodel"
   loaded = tf.saved_model.load(saved_model_dir)
   infer = loaded.signatures["serving_default"]
   
   # Inference
   input_tensor = tf.constant(batch_array, dtype=tf.float32)
   output_dict = infer(input_tensor)
   probs = output_dict[list(output_dict.keys())[0]].numpy()[0]
   ```
   *Rationale:* This accesses the low-level TensorFlow computational graph directly, completely bypassing Keras 2 vs Keras 3 metadata differences.

2. **XGBoost Soil Health Classifier (Model 1):**
   ```python
   import joblib
   # Primary loader
   model = joblib.load("models/xgb_soil_health_best.joblib")
   
   # Resilient fallback loader (JSON-native)
   # from xgboost import XGBClassifier
   # model = XGBClassifier()
   # model.load_model("models/xgb_soil_health_best.json")
   ```

3. **XGBoost Fertilizer Recommendation Engine (Model 2):**
   ```python
   import joblib
   # Primary loader
   model = joblib.load("models/xgb_fertilizer_recommendation_best.joblib")
   
   # Resilient fallback loader (JSON-native)
   # from xgboost import XGBClassifier
   # model = XGBClassifier()
   # model.load_model("models/xgb_fertilizer_recommendation_best.json")
   ```

4. **FastAPI Lifespan Startup Strategy:**
   Load all three models once during FastAPI lifespan startup (`@asynccontextmanager`) and attach them to `app.state.models`. This prevents model reloading latency on incoming HTTP requests.

---

## 7. Next-Step Action Items for FastAPI Backend Implementation

1. **Copy Model Files to `crop_diagnostic_app/`:**
   Copy the following directories and files without modification:
   - `models/efficientnetb0/efficientnetb0_final_savedmodel/`
   - `models/xgb_soil_health_best.joblib` & `models/xgb_soil_health_best.json`
   - `models/xgb_fertilizer_recommendation_best.joblib` & `models/xgb_fertilizer_recommendation_best.json`
   - `models/soil_model_features.json`
   - `models/fertilizer_model_features.json`
   - `models/fertilizer_label_mapping.json`
   - `models/fertilizer_prescriptions_lookup.json`
   - `results/preprocessed_data_efficient/label_encoding.json`
   - `fertilizer_knowledge_base.csv`
   - `integration.py` & `recommendation_engine.py` (as core logic modules)
2. **Install FastAPI Dependencies:**
   Add `fastapi`, `uvicorn[standard]`, and `python-multipart` to the backend dependencies.
3. **Expose REST Endpoints:**
   - `POST /api/diagnose/leaf` — Upload leaf image file, returns predicted condition, confidence, top 3, and Grad-CAM Base64.
   - `POST /api/diagnose/soil` — Soil readings JSON + crop, returns soil health status (Healthy/Unhealthy), confidence, and SHAP drivers.
   - `POST /api/recommend/fertilizer` — Crop, disorder type, affected parameter, level, returns precision fertilizer intervention.
   - `POST /api/diagnose/comprehensive` — Full multimodal evaluation combining image and soil readings with conflict resolution.
