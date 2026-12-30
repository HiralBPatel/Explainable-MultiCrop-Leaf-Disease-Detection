"""Configuration module for crop_diagnostic_app backend.

Defines all filesystem paths, database configuration, model artifacts,
and environment settings using pathlib.Path.
"""

from pathlib import Path
from typing import List

# Base directory paths
APP_DIR: Path = Path(__file__).resolve().parent
BACKEND_DIR: Path = APP_DIR.parent
PROJECT_DIR: Path = BACKEND_DIR.parent
DATA_DIR: Path = BACKEND_DIR / "data"
UPLOADS_DIR: Path = DATA_DIR / "uploads"
REPORTS_DIR: Path = DATA_DIR / "reports"
ML_MODELS_DIR: Path = BACKEND_DIR / "ml_models"

# Database path
DB_PATH: Path = DATA_DIR / "crop_diagnostics.db"

# Leaf disease CNN model paths
CNN_SAVEDMODEL_DIR: Path = ML_MODELS_DIR / "efficientnetb0_savedmodel"
CNN_SAVEDMODEL_ALT_DIR: Path = ML_MODELS_DIR / "efficientnetb0_final_savedmodel"
CNN_METADATA_PATH: Path = ML_MODELS_DIR / "efficientnetb0_metadata.json"
CNN_LABEL_ENCODING_PATH: Path = ML_MODELS_DIR / "label_encoding.json"

# Soil health XGBoost model paths
SOIL_MODEL_JOBLIB_PATH: Path = ML_MODELS_DIR / "xgb_soil_health_best.joblib"
SOIL_MODEL_JSON_PATH: Path = ML_MODELS_DIR / "xgb_soil_health_best.json"
SOIL_FEATURES_PATH: Path = ML_MODELS_DIR / "soil_model_features.json"

# Fertilizer recommendation XGBoost model paths
FERTILIZER_MODEL_JOBLIB_PATH: Path = ML_MODELS_DIR / "xgb_fertilizer_recommendation_best.joblib"
FERTILIZER_MODEL_JOBLIB_ALT_PATH: Path = ML_MODELS_DIR / "xgb_fertilizer_best.joblib"
FERTILIZER_MODEL_JSON_PATH: Path = ML_MODELS_DIR / "xgb_fertilizer_recommendation_best.json"
FERTILIZER_MODEL_JSON_ALT_PATH: Path = ML_MODELS_DIR / "xgb_fertilizer_best.json"
FERTILIZER_LABEL_MAPPING_PATH: Path = ML_MODELS_DIR / "fertilizer_label_mapping.json"
FERTILIZER_FEATURES_PATH: Path = ML_MODELS_DIR / "fertilizer_model_features.json"
FERTILIZER_PRESCRIPTIONS_PATH: Path = ML_MODELS_DIR / "fertilizer_prescriptions_lookup.json"

# Knowledge base CSV
KNOWLEDGE_BASE_CSV_PATH: Path = ML_MODELS_DIR / "fertilizer_knowledge_base.csv"

# Supported crop types
SUPPORTED_CROPS: List[str] = ["Cumin", "Castor", "Papaya", "Guava", "Brinjal"]

# Ensure required directories exist
def ensure_directories() -> None:
    """Ensure data and artifact directories exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ML_MODELS_DIR.mkdir(parents=True, exist_ok=True)

# Call directory check on import
ensure_directories()
