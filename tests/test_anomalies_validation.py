from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_anomalies_rejects_invalid_range():
    r = client.post("/api/anomalies", json={"start_date": "2025-01-02", "end_date": "2025-01-01"})
    assert r.status_code == 400
