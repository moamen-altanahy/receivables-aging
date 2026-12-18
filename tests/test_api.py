"""API tests: the contract the page uses, the headers, the section filter and the write budget."""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
# writes need the admin token, exactly as in production
AUTH = {"Authorization": "Bearer test-admin-token"}


def test_health_answers_with_headers():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.headers.get("x-request-id")
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("x-frame-options") == "DENY"
    assert r.headers.get("referrer-policy") == "no-referrer"


def test_request_id_is_echoed_back():
    r = client.get("/api/health", headers={"x-request-id": "recv-1"})
    assert r.headers["x-request-id"] == "recv-1"


def test_section_returns_only_that_part():
    r = client.get("/api/aging", params={"section": "summary"})
    assert r.status_code == 200
    assert set(r.json()) == {"summary"}


def test_unknown_section_is_a_400():
    r = client.get("/api/aging", params={"section": "nope"})
    assert r.status_code == 400
    assert "unknown section" in r.json()["detail"]


def test_aging_rows_stay_capped():
    r = client.get("/api/aging", params={"limit": 3})
    assert r.status_code == 200
    assert len(r.json()["rows"]) <= 3


def test_write_budget_answers_429():
    codes = [client.post("/api/followups", json={"order_id": "x", "note": "n%d" % i}, headers=AUTH).status_code for i in range(21)]
    assert codes[-1] == 429
