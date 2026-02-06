import shutil
from pathlib import Path

import kagglehub

RAW_DIR = Path("data/01-raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)


def main():
    path = kagglehub.dataset_download("ziya07/network-traffic-anomaly-detection-dataset")
    src = Path(path)

    # Copy everything into data/01-raw for reproducibility
    for p in src.rglob("*"):
        if p.is_file():
            dest = RAW_DIR / p.name
            shutil.copy2(p, dest)

    print("Downloaded to:", RAW_DIR.resolve())
    print("Files:", [f.name for f in RAW_DIR.iterdir() if f.is_file()])


if __name__ == "__main__":
    main()
