from __future__ import annotations

import os
from datetime import UTC, datetime, time, timedelta

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from ..agent.orchestrator import run_chat
from ..agent.tools import get_anomalies
from ..config import settings
from ..db.repositories import fetch_rows_by_range
from ..services.anomaly_service import score_rows
from ..services.pdf_service import generate_report_pdf
from .schemas import (
    AnomalyResult,
    ChatRequest,
    ChatResponse,
    DateRangeRequest,
)

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/anomalies", response_model=AnomalyResult)
async def anomalies(req: DateRangeRequest):
    """
    Date-only anomaly detection:
    - fetch rows from Postgres in date range
    - run model
    - return only detected anomalies
    """
    if req.start_date > req.end_date:
        raise HTTPException(status_code=400, detail="start_date must be <= end_date")

    start_dt = datetime.combine(req.start_date, time.min, tzinfo=UTC)
    end_dt_excl = datetime.combine(req.end_date, time.min, tzinfo=UTC) + timedelta(days=1)

    rows = await fetch_rows_by_range(start_dt, end_dt_excl)

    anomaly_rows, anomaly_count = score_rows(rows)

    return AnomalyResult(
        start_date=req.start_date,
        end_date=req.end_date,
        row_count=len(rows),
        anomaly_count=anomaly_count,
        anomalies=anomaly_rows,
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """
    Natural-language chat:
    - LLM extracts start/end dates
    - Calls tool get_anomalies(start_date,end_date)
    - Summarizes results
    - Returns report link
    """
    out = await run_chat(req.message)

    tool = out.get("tool_result") or {}
    start_date = tool.get("start_date")
    end_date = tool.get("end_date")

    report_url = None
    if start_date and end_date:
        report_url = f"/api/report?start_date={start_date}&end_date={end_date}"

    anomalies = tool.get("anomalies") if isinstance(tool.get("anomalies"), list) else []
    preview = anomalies[:5] if anomalies else None

    return ChatResponse(
        answer=out.get("answer", ""),
        start_date=start_date,
        end_date=end_date,
        row_count=tool.get("row_count"),
        anomaly_count=tool.get("anomaly_count"),
        report_url=report_url,
        anomalies_preview=preview,
    )


@router.get("/report")
async def report(start_date: str, end_date: str):
    """
    Downloadable PDF report for a date range.
    """
    # Reuse the same tool used by chat (fetch + model)
    result = await get_anomalies(start_date=start_date, end_date=end_date, limit=5000)

    filename = f"anomaly_report_{start_date}_to_{end_date}.pdf"
    out_path = os.path.join(settings.reports_dir, filename)

    generate_report_pdf(
        out_path=out_path,
        summary_title="Network Traffic Anomaly Report",
        data=result,
    )

    return FileResponse(out_path, media_type="application/pdf", filename=filename)
