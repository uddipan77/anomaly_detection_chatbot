"""
This:

loads the trained model once (cached)

converts DB rows → DataFrame

aligns columns to training columns

returns only flagged anomalies + scores
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

_MODEL_BUNDLE: dict | None = None


def load_model(model_path: str = "artifacts/models/xgb_anomaly.joblib") -> dict:
    global _MODEL_BUNDLE
    if _MODEL_BUNDLE is None:
        p = Path(model_path)
        if not p.exists():
            raise FileNotFoundError(
                f"Model not found at {model_path}. Train it first with: uv run python scripts/train_xgb.py"
            )
        _MODEL_BUNDLE = joblib.load(p)
    return _MODEL_BUNDLE


def score_rows(
    rows: list[dict[str, Any]],
    model_path: str = "artifacts/models/xgb_anomaly.joblib",
) -> tuple[list[dict], int]:
    if not rows:
        return [], 0

    bundle = load_model(model_path)
    model = bundle["model"]
    feature_names = bundle["feature_names"]
    thr = float(bundle["threshold"])

    X = pd.DataFrame([r["features"] for r in rows])

    # Align columns to training schema
    for col in feature_names:
        if col not in X.columns:
            X[col] = 0
    X = X[feature_names]

    X = X.apply(pd.to_numeric, errors="coerce").fillna(0)

    probs = model.predict_proba(X)[:, 1]  # P(anomaly=1)
    is_anom = probs >= thr

    anomaly_rows = []
    for i, r in enumerate(rows):
        if bool(is_anom[i]):
            anomaly_rows.append({**r, "anomaly_prob": float(probs[i])})

    return anomaly_rows, len(anomaly_rows)
