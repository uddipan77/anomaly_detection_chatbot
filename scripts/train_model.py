from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

TRAIN_PATH = Path("data/02-preprocessed/train_labeled.csv")
VAL_PATH = Path("data/02-preprocessed/val_labeled.csv")
OUT_DIR = Path("artifacts/models")
OUT_DIR.mkdir(parents=True, exist_ok=True)
MODEL_PATH = OUT_DIR / "iforest.joblib"

LABEL_COL = "label"  # confirmed


def prep_X(df: pd.DataFrame):
    X = df.drop(columns=["ts", LABEL_COL]).apply(pd.to_numeric, errors="raise")
    return X


def main():
    train_df = pd.read_csv(TRAIN_PATH)
    val_df = pd.read_csv(VAL_PATH)

    X_train = prep_X(train_df)
    X_val = prep_X(val_df)
    X_val = X_val[X_train.columns]  # align

    y_true = (val_df[LABEL_COL].astype(int).values == 1).astype(int)  # anomaly=1

    pipe = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "model",
                IsolationForest(
                    n_estimators=600,
                    random_state=42,
                    n_jobs=-1,
                    contamination="auto",  # we won't use predict(); we tune threshold ourselves
                ),
            ),
        ]
    )
    pipe.fit(X_train)

    scaler = pipe.named_steps["scaler"]
    model = pipe.named_steps["model"]

    scores = model.score_samples(scaler.transform(X_val))
    # lower score = more anomalous

    quantiles = [0.001, 0.002, 0.005, 0.01, 0.02, 0.03, 0.05, 0.08, 0.10, 0.15, 0.20, 0.30]
    best = None

    true_rate = y_true.mean()
    print(f"Validation true anomaly rate: {true_rate:.3f} (should be ~0.13)")

    for q in quantiles:
        thr = float(np.quantile(scores, q))
        y_pred = (scores <= thr).astype(int)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        prec = precision_score(y_true, y_pred, zero_division=0)
        rec = recall_score(y_true, y_pred, zero_division=0)
        pred_rate = y_pred.mean()

        print(
            f"q={q:0.3f} thr={thr: .6f}  F1={f1:0.3f}  P={prec:0.3f}  R={rec:0.3f}  pred_rate={pred_rate:0.3f}"
        )

        if best is None or f1 > best["f1"]:
            best = {
                "q": q,
                "threshold": thr,
                "f1": f1,
                "precision": prec,
                "recall": rec,
                "pred_rate": pred_rate,
            }

    bundle = {
        "pipeline": pipe,
        "feature_names": list(X_train.columns),
        "label_col": LABEL_COL,
        "threshold": best["threshold"],
        "threshold_quantile": best["q"],
        "val_metrics": {
            "f1": float(best["f1"]),
            "precision": float(best["precision"]),
            "recall": float(best["recall"]),
        },
        "val_pred_rate": float(best["pred_rate"]),
    }

    joblib.dump(bundle, MODEL_PATH)

    print("\n✅ Saved model to:", MODEL_PATH)
    print(
        "Best:",
        {k: bundle[k] for k in ["threshold_quantile", "threshold", "val_pred_rate", "val_metrics"]},
    )


if __name__ == "__main__":
    main()
