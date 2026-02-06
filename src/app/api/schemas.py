from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import BaseModel, Field


# -------------------------
# Anomalies API (date-only)
# -------------------------
class DateRangeRequest(BaseModel):
    start_date: date = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: date = Field(..., description="End date (YYYY-MM-DD)")


class AnomalyResult(BaseModel):
    start_date: date
    end_date: date
    row_count: int
    anomaly_count: int
    anomalies: list[dict[str, Any]]


# -------------------------
# Chat API
# -------------------------
class ChatRequest(BaseModel):
    message: str = Field(..., description="User message in natural language")


class ChatResponse(BaseModel):
    answer: str
    start_date: str | None = None
    end_date: str | None = None
    row_count: int | None = None
    anomaly_count: int | None = None
    report_url: str | None = None
    anomalies_preview: list[dict[str, Any]] | None = None
