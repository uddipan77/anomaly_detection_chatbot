"""
This will:

load the CSV

add a ts column

split into:

data/02-preprocessed/train.csv

data/02-preprocessed/serve.csv (this is what we load into Postgres)
train_labeled.csv

val_labeled.csv

serve_unlabeled.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd

RAW_DIR = Path("data/01-raw")
OUT_DIR = Path("data/02-preprocessed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

LABEL_CANDIDATES = ["label", "Label", "is_anomaly", "anomaly", "Class"]


def find_csv():
    csvs = list(RAW_DIR.glob("*.csv"))
    if not csvs:
        raise FileNotFoundError("No CSV found in data/01-raw.")
    csvs.sort(key=lambda p: p.stat().st_size, reverse=True)
    return csvs[0]


def detect_label_col(df: pd.DataFrame):
    for cand in LABEL_CANDIDATES:
        if cand in df.columns:
            return cand
    return None


def main():
    csv_path = find_csv()
    df = pd.read_csv(csv_path)

    start = pd.Timestamp("2025-01-01 00:00:00", tz="UTC")
    df.insert(0, "ts", start + pd.to_timedelta(np.arange(len(df)), unit="min"))

    label_col = detect_label_col(df)

    df = df.sample(frac=1.0, random_state=42).reset_index(drop=True)

    n = len(df)
    n_train = int(n * 0.7)
    n_val = int(n * 0.1)
    train_df = df.iloc[:n_train].reset_index(drop=True)
    val_df = df.iloc[n_train : n_train + n_val].reset_index(drop=True)
    serve_df = df.iloc[n_train + n_val :].reset_index(drop=True)

    # serving data should not include label
    if label_col and label_col in serve_df.columns:
        serve_df = serve_df.drop(columns=[label_col])

    train_path = OUT_DIR / "train_labeled.csv"
    val_path = OUT_DIR / "val_labeled.csv"
    serve_path = OUT_DIR / "serve_unlabeled.csv"

    train_df.to_csv(train_path, index=False)
    val_df.to_csv(val_path, index=False)
    serve_df.to_csv(serve_path, index=False)

    print("Train:", len(train_df), "Val:", len(val_df), "Serve:", len(serve_df))
    print("Serve ts range:", serve_df["ts"].min(), "→", serve_df["ts"].max())
    print("Label col:", label_col)


if __name__ == "__main__":
    main()
