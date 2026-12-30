"""SQLite persistence module for crop_diagnostic_app backend.

Provides connection management with WAL (Write-Ahead Logging) mode, schema
initialization, and CRUD operations for diagnostic records, leaf scans,
soil assessments, and fertilizer recommendations.
"""

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import DB_PATH, ensure_directories


def get_db_connection(custom_path: Optional[Path] = None) -> sqlite3.Connection:
    """Create and configure a SQLite database connection with WAL mode.

    Args:
        custom_path: Optional custom path to SQLite database file.

    Returns:
        Configured sqlite3.Connection object.
    """
    ensure_directories()
    target_path = custom_path if custom_path is not None else DB_PATH
    target_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(target_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row

    # Enable Write-Ahead Logging (WAL) and foreign keys
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.execute("PRAGMA synchronous=NORMAL;")

    return conn


def init_db(custom_path: Optional[Path] = None) -> None:
    """Initialize database tables and indexes.

    Creates tables:
      - diagnostic_records
      - leaf_scans
      - soil_assessments
      - fertilizer_recommendations

    Args:
        custom_path: Optional custom path to SQLite database file.
    """
    conn = get_db_connection(custom_path)
    try:
        cursor = conn.cursor()

        # 1. Diagnostic records (unified Multimodal assessments)
        cursor.execute(
            """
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
                fertilizer_suppressed INTEGER DEFAULT 0,
                prescriptions_json TEXT,
                image_path TEXT,
                report_path TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # 2. Leaf scans (dedicated leaf inference records)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS leaf_scans (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                crop TEXT NOT NULL,
                image_filename TEXT,
                condition_detected TEXT,
                normalized_disease TEXT,
                condition_type TEXT,
                confidence_pct REAL,
                confidence_alert INTEGER DEFAULT 0,
                gradcam_path TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # 3. Soil assessments (soil health predictions)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS soil_assessments (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                crop TEXT NOT NULL,
                soil_status TEXT,
                health_probability REAL,
                salinity_cliff_alert INTEGER DEFAULT 0,
                deficiencies_json TEXT,
                toxicities_json TEXT,
                raw_parameters_json TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # 4. Fertilizer recommendations
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS fertilizer_recommendations (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                crop TEXT NOT NULL,
                condition_type TEXT,
                affected_parameter TEXT,
                parameter_level TEXT,
                intervention_class_id INTEGER,
                intervention_class_name TEXT,
                recommended_fertilizer TEXT,
                dosage TEXT,
                farmer_advisory TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # Create indexing for rapid history lookup
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_diag_crop_time ON diagnostic_records(crop, timestamp);"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_leaf_crop_time ON leaf_scans(crop, timestamp);"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_soil_crop_time ON soil_assessments(crop, timestamp);"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_fert_crop_time ON fertilizer_recommendations(crop, timestamp);"
        )

        conn.commit()
    finally:
        conn.close()


def save_diagnostic_record(
    record_data: Dict[str, Any], custom_path: Optional[Path] = None
) -> str:
    """Insert or update a comprehensive diagnostic record.

    Args:
        record_data: Dictionary containing fields for diagnostic_records table.
        custom_path: Optional custom path to database.

    Returns:
        The record ID (str).
    """
    record_id = str(record_data.get("id") or f"diag_{uuid.uuid4().hex[:12]}")
    timestamp = record_data.get(
        "timestamp", datetime.now(timezone.utc).isoformat()
    )
    crop = str(record_data.get("crop", ""))

    leaf_condition = record_data.get("leaf_condition")
    condition_type = record_data.get("condition_type")
    confidence = (
        float(record_data["confidence"])
        if record_data.get("confidence") is not None
        else None
    )
    soil_status = record_data.get("soil_status")
    soil_probability = (
        float(record_data["soil_probability"])
        if record_data.get("soil_probability") is not None
        else None
    )
    primary_cause = record_data.get("primary_cause")
    fertilizer_suppressed = int(
        bool(record_data.get("fertilizer_suppressed", False))
    )

    prescriptions = record_data.get("prescriptions_json")
    if isinstance(prescriptions, (dict, list)):
        prescriptions_json = json.dumps(prescriptions)
    else:
        prescriptions_json = (
            str(prescriptions) if prescriptions is not None else "[]"
        )

    image_path = record_data.get("image_path")
    report_path = record_data.get("report_path")

    conn = get_db_connection(custom_path)
    try:
        with conn:
            conn.execute(
                """
                INSERT INTO diagnostic_records (
                    id, timestamp, crop, leaf_condition, condition_type,
                    confidence, soil_status, soil_probability, primary_cause,
                    fertilizer_suppressed, prescriptions_json, image_path, report_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    timestamp = excluded.timestamp,
                    crop = excluded.crop,
                    leaf_condition = excluded.leaf_condition,
                    condition_type = excluded.condition_type,
                    confidence = excluded.confidence,
                    soil_status = excluded.soil_status,
                    soil_probability = excluded.soil_probability,
                    primary_cause = excluded.primary_cause,
                    fertilizer_suppressed = excluded.fertilizer_suppressed,
                    prescriptions_json = excluded.prescriptions_json,
                    image_path = excluded.image_path,
                    report_path = excluded.report_path;
                """,
                (
                    record_id,
                    timestamp,
                    crop,
                    leaf_condition,
                    condition_type,
                    confidence,
                    soil_status,
                    soil_probability,
                    primary_cause,
                    fertilizer_suppressed,
                    prescriptions_json,
                    image_path,
                    report_path,
                ),
            )
        return record_id
    finally:
        conn.close()


def get_diagnostic_history(
    limit: int = 50,
    offset: int = 0,
    crop: Optional[str] = None,
    custom_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """Retrieve historical diagnostic records.

    Args:
        limit: Maximum number of records to return.
        offset: Offset for pagination.
        crop: Optional crop filter.
        custom_path: Optional custom path to database.

    Returns:
        List of diagnostic record dictionaries.
    """
    conn = get_db_connection(custom_path)
    try:
        cursor = conn.cursor()
        if crop:
            cursor.execute(
                """
                SELECT * FROM diagnostic_records
                WHERE crop = ?
                ORDER BY timestamp DESC
                LIMIT ? OFFSET ?;
                """,
                (crop, limit, offset),
            )
        else:
            cursor.execute(
                """
                SELECT * FROM diagnostic_records
                ORDER BY timestamp DESC
                LIMIT ? OFFSET ?;
                """,
                (limit, offset),
            )
        rows = cursor.fetchall()
        result = []
        for row in rows:
            record = dict(row)
            if record.get("prescriptions_json"):
                try:
                    record["prescriptions"] = json.loads(
                        record["prescriptions_json"]
                    )
                except Exception:
                    record["prescriptions"] = []
            result.append(record)
        return result
    finally:
        conn.close()


def get_record_by_id(
    record_id: str, custom_path: Optional[Path] = None
) -> Optional[Dict[str, Any]]:
    """Retrieve a single diagnostic record by its ID.

    Args:
        record_id: Unique record ID.
        custom_path: Optional custom path to database.

    Returns:
        Record dictionary if found, None otherwise.
    """
    conn = get_db_connection(custom_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM diagnostic_records WHERE id = ?;", (record_id,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        record = dict(row)
        if record.get("prescriptions_json"):
            try:
                record["prescriptions"] = json.loads(
                    record["prescriptions_json"]
                )
            except Exception:
                record["prescriptions"] = []
        return record
    finally:
        conn.close()


def save_leaf_scan(
    scan_data: Dict[str, Any], custom_path: Optional[Path] = None
) -> str:
    """Save an isolated leaf disease scan record.

    Args:
        scan_data: Dictionary of scan details.
        custom_path: Optional database path.

    Returns:
        The scan ID (str).
    """
    scan_id = str(scan_data.get("id") or f"leaf_{uuid.uuid4().hex[:12]}")
    timestamp = scan_data.get(
        "timestamp", datetime.now(timezone.utc).isoformat()
    )
    crop = str(scan_data.get("crop", ""))
    image_filename = scan_data.get("image_filename")
    condition_detected = scan_data.get("condition_detected")
    normalized_disease = scan_data.get("normalized_disease")
    condition_type = scan_data.get("condition_type")
    confidence_pct = (
        float(scan_data["confidence_pct"])
        if scan_data.get("confidence_pct") is not None
        else None
    )
    confidence_alert = int(bool(scan_data.get("confidence_alert", False)))
    gradcam_path = scan_data.get("gradcam_path")

    conn = get_db_connection(custom_path)
    try:
        with conn:
            conn.execute(
                """
                INSERT INTO leaf_scans (
                    id, timestamp, crop, image_filename, condition_detected,
                    normalized_disease, condition_type, confidence_pct,
                    confidence_alert, gradcam_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    scan_id,
                    timestamp,
                    crop,
                    image_filename,
                    condition_detected,
                    normalized_disease,
                    condition_type,
                    confidence_pct,
                    confidence_alert,
                    gradcam_path,
                ),
            )
        return scan_id
    finally:
        conn.close()


def save_soil_assessment(
    soil_data: Dict[str, Any], custom_path: Optional[Path] = None
) -> str:
    """Save an isolated soil assessment record.

    Args:
        soil_data: Dictionary of soil assessment details.
        custom_path: Optional database path.

    Returns:
        The assessment ID (str).
    """
    assessment_id = str(
        soil_data.get("id") or f"soil_{uuid.uuid4().hex[:12]}"
    )
    timestamp = soil_data.get(
        "timestamp", datetime.now(timezone.utc).isoformat()
    )
    crop = str(soil_data.get("crop", ""))
    soil_status = soil_data.get("soil_status")
    health_probability = (
        float(soil_data["health_probability"])
        if soil_data.get("health_probability") is not None
        else None
    )
    salinity_cliff_alert = int(
        bool(soil_data.get("salinity_cliff_alert", False))
    )

    deficiencies = soil_data.get("deficiencies")
    deficiencies_json = (
        json.dumps(deficiencies)
        if isinstance(deficiencies, (list, dict))
        else str(deficiencies or "[]")
    )

    toxicities = soil_data.get("toxicities")
    toxicities_json = (
        json.dumps(toxicities)
        if isinstance(toxicities, (list, dict))
        else str(toxicities or "[]")
    )

    raw_params = soil_data.get("raw_parameters")
    raw_parameters_json = (
        json.dumps(raw_params)
        if isinstance(raw_params, dict)
        else str(raw_params or "{}")
    )

    conn = get_db_connection(custom_path)
    try:
        with conn:
            conn.execute(
                """
                INSERT INTO soil_assessments (
                    id, timestamp, crop, soil_status, health_probability,
                    salinity_cliff_alert, deficiencies_json, toxicities_json,
                    raw_parameters_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    assessment_id,
                    timestamp,
                    crop,
                    soil_status,
                    health_probability,
                    salinity_cliff_alert,
                    deficiencies_json,
                    toxicities_json,
                    raw_parameters_json,
                ),
            )
        return assessment_id
    finally:
        conn.close()


def save_fertilizer_recommendation(
    rec_data: Dict[str, Any], custom_path: Optional[Path] = None
) -> str:
    """Save an isolated fertilizer recommendation record.

    Args:
        rec_data: Dictionary of recommendation details.
        custom_path: Optional database path.

    Returns:
        The recommendation ID (str).
    """
    rec_id = str(rec_data.get("id") or f"fert_{uuid.uuid4().hex[:12]}")
    timestamp = rec_data.get(
        "timestamp", datetime.now(timezone.utc).isoformat()
    )
    crop = str(rec_data.get("crop", ""))
    condition_type = rec_data.get("condition_type")
    affected_parameter = rec_data.get("affected_parameter")
    parameter_level = rec_data.get("parameter_level")
    intervention_class_id = (
        int(rec_data["intervention_class_id"])
        if rec_data.get("intervention_class_id") is not None
        else None
    )
    intervention_class_name = rec_data.get("intervention_class_name")
    recommended_fertilizer = rec_data.get("recommended_fertilizer")
    dosage = rec_data.get("dosage")
    farmer_advisory = rec_data.get("farmer_advisory")

    conn = get_db_connection(custom_path)
    try:
        with conn:
            conn.execute(
                """
                INSERT INTO fertilizer_recommendations (
                    id, timestamp, crop, condition_type, affected_parameter,
                    parameter_level, intervention_class_id, intervention_class_name,
                    recommended_fertilizer, dosage, farmer_advisory
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    rec_id,
                    timestamp,
                    crop,
                    condition_type,
                    affected_parameter,
                    parameter_level,
                    intervention_class_id,
                    intervention_class_name,
                    recommended_fertilizer,
                    dosage,
                    farmer_advisory,
                ),
            )
        return rec_id
    finally:
        conn.close()
