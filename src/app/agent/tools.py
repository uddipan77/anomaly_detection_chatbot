from datetime import UTC, date, datetime, time, timedelta

from ..db.repositories import fetch_rows_by_range
from ..services.anomaly_service import score_rows


async def get_anomalies(start_date: str, end_date: str, limit: int = 2000):
    """
    start_date/end_date: 'YYYY-MM-DD'
    Returns: dict with row_count, anomaly_count, anomalies (full rows)
    """
    sd = date.fromisoformat(start_date)
    ed = date.fromisoformat(end_date)

    start_dt = datetime.combine(sd, time.min, tzinfo=UTC)
    end_dt_excl = datetime.combine(ed, time.min, tzinfo=UTC) + timedelta(days=1)

    rows = await fetch_rows_by_range(start_dt, end_dt_excl, limit=limit)
    anomaly_rows, anomaly_count = score_rows(rows)

    return {
        "start_date": start_date,
        "end_date": end_date,
        "row_count": len(rows),
        "anomaly_count": anomaly_count,
        "anomalies": anomaly_rows,
    }
