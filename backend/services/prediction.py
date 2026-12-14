
import logging
import joblib
import pandas as pd

logger = logging.getLogger(__name__)

MODEL_PATH = "backend/models/traffic_model.pkl"


def _load_or_rebuild_model(model_path: str = MODEL_PATH) -> dict:
    """Load the serialized model artifact, rebuilding it if unpickling fails across versions."""
    try:
        return joblib.load(model_path)
    except Exception as exc:
        logger.warning(
            "Failed to load model artifact %s (%s). Rebuilding with current scikit-learn...",
            model_path,
            exc,
        )
        from backend.ml.train import train_and_evaluate

        train_and_evaluate(model_path=model_path, force_promote=True)
        return joblib.load(model_path)


# Load trained model
saved_data = _load_or_rebuild_model(MODEL_PATH)

pipeline = saved_data["pipeline"]
low_threshold = saved_data["low_threshold"]
high_threshold = saved_data["high_threshold"]
features = saved_data["features"]


def predict_traffic(input_data):

    # Convert input into DataFrame
    input_df = pd.DataFrame(
        [input_data],
        columns=features
    )

    # Predict traffic category
    prediction = pipeline.predict(input_df)[0]

    # Get prediction probabilities
    probabilities = pipeline.predict_proba(input_df)[0]

    classes = pipeline.classes_

    confidence = {
        str(label): round(float(prob), 4)
        for label, prob in zip(classes, probabilities)
    }

    return {
        "predicted_traffic_level": str(prediction),
        "confidence": confidence,
        "thresholds": {
            "low_max": float(low_threshold),
            "medium_max": float(high_threshold)
        }
    }
