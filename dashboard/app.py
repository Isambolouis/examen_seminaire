"""
Tableau de bord Flask — Prédiction du prix des maisons
Affiche les métriques du modèle, les graphiques EDA et permet des prédictions.
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = Flask(__name__, static_folder="static", template_folder="templates")

_model = None
_metrics = None
_feature_names = None
_preprocessing_info = None


def load_artifacts():
    global _model, _metrics, _feature_names, _preprocessing_info
    _model = joblib.load(MODELS_DIR / "best_model.joblib")
    with open(MODELS_DIR / "metrics.json", encoding="utf-8") as f:
        _metrics = json.load(f)
    with open(MODELS_DIR / "feature_names.json", encoding="utf-8") as f:
        _feature_names = json.load(f)
    with open(MODELS_DIR / "preprocessing_info.json", encoding="utf-8") as f:
        _preprocessing_info = json.load(f)


def preprocess_input(form_data: dict) -> pd.DataFrame:
    """Construit une ligne complète avec imputation pour les champs manquants."""
    row = {}
    for feat in _feature_names:
        if feat in form_data and form_data[feat] not in ("", None):
            val = form_data[feat]
            if feat in _preprocessing_info.get("numeric_cols", []):
                row[feat] = float(val)
            else:
                row[feat] = str(val)
        elif feat in _preprocessing_info.get("medians", {}):
            row[feat] = _preprocessing_info["medians"][feat]
        elif feat in _preprocessing_info.get("modes", {}):
            row[feat] = _preprocessing_info["modes"][feat]
        else:
            row[feat] = 0
    return pd.DataFrame([row], columns=_feature_names)


def predict_price(form_data: dict) -> float:
    X = preprocess_input(form_data)
    pred_log = _model.predict(X)[0]
    return float(np.expm1(pred_log))


@app.route("/")
def index():
    if _model is None:
        load_artifacts()
    feature_importance = []
    fi_path = MODELS_DIR / "feature_importance.json"
    if fi_path.exists():
        with open(fi_path, encoding="utf-8") as f:
            feature_importance = json.load(f)

    return render_template(
        "index.html",
        metrics=_metrics,
        feature_importance=feature_importance[:15],
        model_name=_metrics.get("best_model", "XGBoost"),
        n_features=len(_feature_names),
    )


@app.route("/api/predict", methods=["POST"])
def predict():
    if _model is None:
        load_artifacts()
    data = request.get_json() or {}
    try:
        price = predict_price(data)
        return jsonify({"success": True, "price": round(price, 2)})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/metrics")
def api_metrics():
    return jsonify(_metrics)


if __name__ == "__main__":
    load_artifacts()
    app.run(debug=True, host="0.0.0.0", port=5000)
