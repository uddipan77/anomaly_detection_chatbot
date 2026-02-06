import asyncio
import os

import asyncpg
from dotenv import load_dotenv

load_dotenv()

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS network_traffic (
  id BIGSERIAL PRIMARY KEY,
  ts TIMESTAMPTZ NOT NULL,
  features JSONB NOT NULL,
  label INTEGER,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_network_traffic_ts ON network_traffic (ts);
CREATE INDEX IF NOT EXISTS idx_network_traffic_features_gin ON network_traffic USING GIN (features);
"""


def get_db_config():
    return dict(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        user=os.getenv("POSTGRES_USER", "anomaly"),
        password=os.getenv("POSTGRES_PASSWORD", "anomaly"),
        database=os.getenv("POSTGRES_DB", "anomalydb"),
    )


async def main():
    cfg = get_db_config()
    print("Connecting with:", cfg)
    conn = await asyncpg.connect(**cfg)
    try:
        await conn.execute(CREATE_SQL)
        print("✅ network_traffic table ensured.")
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(main())
