"""
app.py — Flask Backend for Bank Marketing Prediction
-----------------------------------------------------
Loads the saved scikit-learn ML pipeline (created by
notebooks/03_model_training_evaluation.ipynb) and serves predictions.
"""

import os
import joblib
import pandas as pd
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "bank_marketing_pipeline.joblib")

pipeline = None


def load_model():
    """Load the saved preprocessing + classification pipeline."""
    global pipeline
    try:
        pipeline = joblib.load(MODEL_PATH)
        print(f"Model loaded from {MODEL_PATH}")
    except FileNotFoundError:
        pipeline = None
        print(f"Model file not found at {MODEL_PATH}")
    except Exception as exc:
        pipeline = None
        print(f"Error loading model: {exc}")


load_model()

REQUIRED_FIELDS = [
    "age", "job", "marital", "education", "default",
    "balance", "housing", "loan", "contact", "day",
    "month", "campaign", "pdays", "previous", "poutcome",
]

VALID_CATEGORIES = {
    "job": [
        "admin.", "blue-collar", "entrepreneur", "housemaid",
        "management", "retired", "self-employed", "services",
        "student", "technician", "unemployed", "unknown",
    ],
    "marital": ["married", "single", "divorced"],
    "education": ["primary", "secondary", "tertiary", "unknown"],
    "default": ["yes", "no"],
    "housing": ["yes", "no"],
    "loan": ["yes", "no"],
    "contact": ["cellular", "telephone", "unknown"],
    "month": ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"],
    "poutcome": ["unknown", "failure", "success", "other"],
}


def validate_input(data):
    """Validate incoming JSON fields."""
    errors = []

    for field in REQUIRED_FIELDS:
        if field not in data or data[field] is None or str(data[field]).strip() == "":
            errors.append(f"Missing required field: '{field}'")

    if errors:
        return errors

    # Check numerical fields
    int_checks = [
        ("age", 18, 100),
        ("balance", None, None),
        ("day", 1, 31),
        ("campaign", 1, None),
        ("pdays", -1, None),
        ("previous", 0, None),
    ]
    for field, min_val, max_val in int_checks:
        try:
            val = data[field]
            if isinstance(val, bool):
                raise ValueError
            num = int(val)
            if min_val is not None and num < min_val:
                errors.append(f"'{field}' must be at least {min_val}.")
            if max_val is not None and num > max_val:
                errors.append(f"'{field}' must be at most {max_val}.")
        except (ValueError, TypeError):
            errors.append(f"'{field}' must be a valid integer.")

    # Check categorical fields
    for field, allowed in VALID_CATEGORIES.items():
        val = str(data.get(field, "")).strip().lower()
        if val not in allowed:
            errors.append(f"'{field}' must be one of: {allowed}")

    return errors


def prepare_dataframe(data):
    """Build a single-row DataFrame matching the 15 training input columns."""
    row = {
        "age": int(data["age"]),
        "job": str(data["job"]).strip().lower(),
        "marital": str(data["marital"]).strip().lower(),
        "education": str(data["education"]).strip().lower(),
        "default": str(data["default"]).strip().lower(),
        "balance": int(data["balance"]),
        "housing": str(data["housing"]).strip().lower(),
        "loan": str(data["loan"]).strip().lower(),
        "contact": str(data["contact"]).strip().lower(),
        "day": int(data["day"]),
        "month": str(data["month"]).strip().lower(),
        "campaign": int(data["campaign"]),
        "pdays": int(data["pdays"]),
        "previous": int(data["previous"]),
        "poutcome": str(data["poutcome"]).strip().lower(),
    }
    return pd.DataFrame([row], columns=REQUIRED_FIELDS)


@app.route("/", methods=["GET"])
def home():
    """Serve the frontend page."""
    return render_template("index.html")


@app.route("/api", methods=["GET"])
def api_welcome():
    """API welcome endpoint."""
    return jsonify({
        "message": "Bank Marketing Campaign Prediction API",
        "endpoints": {
            "GET /": "Web frontend",
            "GET /api": "API info",
            "GET /health": "Health check",
            "POST /predict": "Predict subscription",
        },
    }), 200


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    model_loaded = pipeline is not None
    return jsonify({
        "status": "healthy" if model_loaded else "unhealthy",
        "model_loaded": model_loaded,
    }), 200 if model_loaded else 503


@app.route("/predict", methods=["POST"])
def predict():
    """Predict whether a customer will subscribe to a term deposit."""
    if pipeline is None:
        return jsonify({"error": "Model not loaded."}), 503

    if not request.is_json:
        return jsonify({"error": "Request must be JSON."}), 400

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid or malformed JSON."}), 400

    errors = validate_input(data)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    try:
        input_df = prepare_dataframe(data)
        pred = int(pipeline.predict(input_df)[0])
        prob_yes = round(float(pipeline.predict_proba(input_df)[0][1]) * 100, 2)

        predicted_class = "yes" if pred == 1 else "no"
        if predicted_class == "yes":
            message = f"Customer is LIKELY to subscribe (probability: {prob_yes}%)."
        else:
            message = f"Customer is UNLIKELY to subscribe (probability: {prob_yes}%)."

        return jsonify({
            "prediction": predicted_class,
            "subscribe_probability": prob_yes,
            "message": message,
        }), 200

    except Exception:
        return jsonify({"error": "An error occurred while making the prediction."}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
