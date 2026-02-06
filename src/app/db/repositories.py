from datetime import datetime

from .postgres import get_pool


async def fetch_rows_by_range(start_dt: datetime, end_dt_exclusive: datetime, limit: int = 5000):
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT id, ts, features
            FROM network_traffic
            WHERE ts >= $1 AND ts < $2
            ORDER BY ts ASC
            LIMIT $3
            """,
            start_dt,
            end_dt_exclusive,
            limit,
        )

    out = []
    for r in rows:
        feats = r["features"]
        # asyncpg usually returns JSONB as dict, but keep it robust:
        if isinstance(feats, dict):
            features = feats
        else:
            # fallback if it ever comes as string
            import json

            features = json.loads(feats)

        out.append(
            {
                "id": r["id"],
                "ts": r["ts"].isoformat(),
                "features": features,
            }
        )
    return out
