import json
import os
from datetime import UTC, datetime, timedelta

import asyncpg
import pytest

from app.db.repositories import fetch_rows_by_range


@pytest.mark.integration
@pytest.mark.asyncio
async def test_postgres_roundtrip_and_repository_fetch():
    """
    Integration test:
    - connects to Postgres using env vars
    - ensures table exists (expects scripts/init_db.py ran in CI OR table already exists locally)
    - inserts 2 rows
    - verifies repository fetch_rows_by_range returns them
    """
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = int(os.getenv("POSTGRES_PORT", "5433"))
    user = os.getenv("POSTGRES_USER", "anomaly")
    password = os.getenv("POSTGRES_PASSWORD", "anomaly")
    database = os.getenv("POSTGRES_DB", "anomalydb")

    conn = await asyncpg.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
    )

    try:
        # Clean slate for deterministic test
        await conn.execute("DELETE FROM network_traffic;")

        now = datetime.now(UTC).replace(microsecond=0)
        row1_ts = now
        row2_ts = now + timedelta(minutes=1)

        row1_features = {
            "packet_size": 123,
            "src_port": 443,
            "dst_port": 51515,
            "tcp_flags_SYN": True,
        }
        row2_features = {
            "packet_size": 999,
            "src_port": 80,
            "dst_port": 51516,
            "tcp_flags_ACK": True,
        }

        await conn.execute(
            "INSERT INTO network_traffic (ts, features) VALUES ($1, $2::jsonb);",
            row1_ts,
            json.dumps(row1_features),
        )
        await conn.execute(
            "INSERT INTO network_traffic (ts, features) VALUES ($1, $2::jsonb);",
            row2_ts,
            json.dumps(row2_features),
        )

        # Use your actual repository function (this is the “integration” part)
        start = now - timedelta(minutes=1)
        end_excl = now + timedelta(minutes=5)

        rows = await fetch_rows_by_range(start, end_excl, limit=10)

        assert len(rows) == 2
        assert rows[0]["features"]["packet_size"] in (123, 999)
        assert rows[1]["features"]["packet_size"] in (123, 999)

    finally:
        await conn.close()
