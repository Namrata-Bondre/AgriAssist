"""
ML integration service.

This module does NOT implement or train any machine learning model.
It only provides a clean bridge to Mona's ML module, which is expected
to live at: backend/ml/predict.py and expose a function:

    predict_image(image_path: str) -> dict

Expected return shape from Mona's predict_image():
    {
        "crop": "Corn",
        "disease": "Common Rust",
        "confidence": 98.45
    }

If Mona's ML files are not yet present, this service raises a clear,
descriptive MLServiceUnavailableError instead of crashing the app.
"""

"""
ML integration service for AgriAssist.
Connects the existing FastAPI backend to Mona's ML prediction module.
"""

import importlib.util
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
ML_DIR = BASE_DIR / "ml"

ML_PREDICT_MODULE_PATH = ML_DIR / "prediction.py"
ML_MODEL_PATH = ML_DIR / "mobilenetv3_finetuned.keras"
ML_CLASS_MAPPING_PATH = ML_DIR / "class_mapping.json"
ML_OOD_PROFILE_PATH = ML_DIR / "ood_profiles.npz"
ML_OOD_THRESHOLD_PATH = ML_DIR / "ood_thresholds.json"


class MLServiceUnavailableError(Exception):
    """Raised when the ML module or required model files are unavailable."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def _check_ml_files_present() -> list[str]:
    required_files = [
        ML_PREDICT_MODULE_PATH,
        ML_MODEL_PATH,
        ML_CLASS_MAPPING_PATH,
        ML_OOD_PROFILE_PATH,
        ML_OOD_THRESHOLD_PATH,
    ]

    return [
        f"backend/ml/{file.name} is missing"
        for file in required_files
        if not file.is_file()
    ]


def _load_predict_function():
    missing = _check_ml_files_present()

    if missing:
        raise MLServiceUnavailableError(
            "ML files are missing: " + "; ".join(missing)
        )

    spec = importlib.util.spec_from_file_location(
        "agriassist_ml_prediction",
        ML_PREDICT_MODULE_PATH,
    )

    if spec is None or spec.loader is None:
        raise MLServiceUnavailableError(
            "Could not load backend/ml/prediction.py."
        )

    module = importlib.util.module_from_spec(spec)

    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        raise MLServiceUnavailableError(
            f"Could not initialize the ML model: {exc}"
        ) from exc

    predict_image = getattr(module, "predict_image", None)

    if not callable(predict_image):
        raise MLServiceUnavailableError(
            "prediction.py must define a callable predict_image(image_path)."
        )

    return predict_image


def predict_disease(image_path: str) -> dict[str, Any]:
    """Predict crop disease and normalize the result for FastAPI."""

    predict_image = _load_predict_function()

    try:
        result = predict_image(str(image_path))
    except Exception as exc:
        raise MLServiceUnavailableError(
            f"The ML prediction failed: {exc}"
        ) from exc

    if not isinstance(result, dict):
        raise MLServiceUnavailableError(
            "The ML model returned an invalid response."
        )

    prediction_status = result.get("status")

    if prediction_status == "ERROR":
        raise MLServiceUnavailableError(
            str(result.get("reason") or "The ML prediction failed.")
        )

    if prediction_status == "UNKNOWN":
        raise MLServiceUnavailableError(
            "The image could not be confidently matched to a supported class."
        )

    if prediction_status != "SUPPORTED":
        raise MLServiceUnavailableError(
            f"Unexpected ML prediction status: {prediction_status!r}"
        )

    predicted_class = result.get("disease")
    confidence = result.get("confidence")

    if not predicted_class or confidence is None:
        raise MLServiceUnavailableError(
            "The ML model did not return disease and confidence values."
        )

    predicted_class = str(predicted_class)

    if "_" in predicted_class:
        crop, disease_name = predicted_class.split("_", 1)
    else:
        crop = "Unknown"
        disease_name = predicted_class

    try:
        confidence = float(confidence)
    except (TypeError, ValueError) as exc:
        raise MLServiceUnavailableError(
            "The ML model returned an invalid confidence value."
        ) from exc

    return {
        "crop": crop,
        "disease": disease_name,
        "confidence": confidence,
    }
