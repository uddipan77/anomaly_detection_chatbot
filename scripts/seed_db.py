import asyncio
import json
import os
from pathlib import Path

import asyncpg
import pandas as pd
from dotenv import load_dotenv

# IMPORTANT: load .env into process env vars
load_dotenv()

SERVE_PATH = Path("data/02-preprocessed/serve_unlabeled.csv")


def get_db_config():
    return dict(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        user=os.getenv("POSTGRES_USER", "anomaly"),
        password=os.getenv("POSTGRES_PASSWORD", "anomaly"),
        database=os.getenv("POSTGRES_DB", "anomalydb"),
    )


async def main():
    if not SERVE_PATH.exists():
        raise FileNotFoundError(
            "serve_unlabeled.csv not found. Run add_datetime_and_split.py first."
        )

    df = pd.read_csv(SERVE_PATH)
    if "ts" not in df.columns:
        raise ValueError("serve_unlabeled.csv must contain 'ts' column.")

    # Convert ts to timestamp
    df["ts"] = pd.to_datetime(df["ts"], utc=True)

    cfg = get_db_config()
    print("Connecting with:", cfg)  # helpful debug

    conn = await asyncpg.connect(**cfg)

    try:
        await conn.execute("TRUNCATE TABLE network_traffic;")

        insert_sql = """
        INSERT INTO network_traffic (ts, features, label)
        VALUES ($1, $2::jsonb, $3)
        """

        records = []
        for _, row in df.iterrows():
            features = row.to_dict()
            ts = features.pop("ts")
            records.append((ts.to_pydatetime(), json.dumps(features), None))  # label NULL

        await conn.executemany(insert_sql, records)

        count = await conn.fetchval("SELECT COUNT(*) FROM network_traffic;")
        min_ts = await conn.fetchval("SELECT MIN(ts) FROM network_traffic;")
        max_ts = await conn.fetchval("SELECT MAX(ts) FROM network_traffic;")

        print(f"Seeded rows: {count}")
        print(f"ts range: {min_ts} → {max_ts}")

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(main())
