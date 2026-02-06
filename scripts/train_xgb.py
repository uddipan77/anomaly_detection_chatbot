from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score
from xgboost import XGBClassifier

TRAIN_PATH = Path("data/02-preprocessed/train_labeled.csv")
VAL_PATH = Path("data/02-preprocessed/val_labeled.csv")
OUT_DIR = Path("artifacts/models")
OUT_DIR.mkdir(parents=True, exist_ok=True)
MODEL_PATH = OUT_DIR / "xgb_anomaly.joblib"

LABEL_COL = "label"


def prep_X_y(df: pd.DataFrame):
    X = df.drop(columns=["ts", LABEL_COL]).apply(pd.to_numeric, errors="coerce").fillna(0)
    y = df[LABEL_COL].astype(int).values
    return X, y


def main():
    train_df = pd.read_csv(TRAIN_PATH)
    val_df = pd.read_csv(VAL_PATH)

    X_train, y_train = prep_X_y(train_df)
    X_val, y_val = prep_X_y(val_df)
    X_val = X_val[X_train.columns]  # align columns

    print("Train size:", len(X_train), "Val size:", len(X_val))
    print("Val anomaly rate:", y_val.mean())

    model = XGBClassifier(
        n_estimators=800,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        reg_lambda=1.0,
        objective="binary:logistic",
        eval_metric="logloss",
        n_jobs=-1,
        random_state=42,
    )

    model.fit(X_train, y_train)

    # Probabilities for class 1 (anomaly)
    p = model.predict_proba(X_val)[:, 1]

    thresholds = np.linspace(0.05, 0.95, 19)
    best = None
    for t in thresholds:
        y_pred = (p >= t).astype(int)
        f1 = f1_score(y_val, y_pred, zero_division=0)
        prec = precision_score(y_val, y_pred, zero_division=0)
        rec = recall_score(y_val, y_pred, zero_division=0)
        pred_rate = y_pred.mean()
        print(f"thr={t:.2f}  F1={f1:.3f}  P={prec:.3f}  R={rec:.3f}  pred_rate={pred_rate:.3f}")

        if best is None or f1 > best["f1"]:
            best = {
                "threshold": float(t),
                "f1": float(f1),
                "precision": float(prec),
                "recall": float(rec),
                "pred_rate": float(pred_rate),
            }

    bundle = {
        "model_type": "xgb",
        "model": model,
        "feature_names": list(X_train.columns),
        "threshold": best["threshold"],
        "val_metrics": {"f1": best["f1"], "precision": best["precision"], "recall": best["recall"]},
        "val_pred_rate": best["pred_rate"],
    }

    joblib.dump(bundle, MODEL_PATH)
    print("\n✅ Saved:", MODEL_PATH)
    print(
        "Best:",
        {
            "threshold": bundle["threshold"],
            "val_metrics": bundle["val_metrics"],
            "val_pred_rate": bundle["val_pred_rate"],
        },
    )


if __name__ == "__main__":
    main()
