"""The security axis, proven rather than asserted: a write without the token is refused, and a
write with it leaves an audit row naming the actor, the action, the IP and the request id."""
import os

os.environ.setdefault("ADMIN_TOKEN", "test-admin-token")
os.environ.setdefault("SQLITE_PATH", "/tmp/security-test.db")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

TOKEN = os.environ["ADMIN_TOKEN"]
AUTH = {"Authorization": f"Bearer {TOKEN}"}
def _first_order(client):
    """One real order, so the follow-up lands on a row that exists rather than a made-up id."""
    rows = client.get("/api/orders?limit=1").json().get("rows") or []
    if rows:
        return rows[0]["order_id"]
    from app.db import Database, init_db

    database = Database()
    init_db(database)
    database.execute(
        "INSERT INTO orders (order_id, status, purchase_date, price, freight, amount) VALUES (?,?,?,?,?,?)",
        ("security-test-order", "delivered", "2018-01-01", 10, 1, 11),
    )
    return "security-test-order"


@pytest.fixture(scope="module")
def client():
    from app.db import Database, init_db
    from app.main import app

    init_db(Database())
    return TestClient(app)


def test_a_write_without_the_token_is_refused(client):
    r = client.post("/api/followups", json={"order_id": _first_order(client) or "none", "action": "call", "note": "security test"})
    assert r.status_code == 403, r.text
    assert r.json()["error"] == "forbidden"
    assert r.json()["request_id"], "a refusal must carry the request id that ties it to the log"


def test_a_write_with_a_wrong_token_is_refused(client):
    r = client.post("/api/followups", headers={"Authorization": "Bearer not-the-token"}, json={"order_id": "x", "action": "call", "note": "security test"})
    assert r.status_code == 403


def test_the_audit_log_is_not_readable_without_the_token(client):
    assert client.get("/api/audit").status_code == 403


def test_a_write_with_the_token_leaves_an_audit_row(client):
    before = client.get("/api/audit?limit=100", headers=AUTH).json()["count"]
    order_id = _first_order(client)
    assert order_id, "the fixture needs at least one seeded order"
    r = client.post("/api/followups", json={"order_id": order_id, "action": "call", "note": "security test"}, headers=AUTH)
    assert r.status_code in (200, 201), r.text
    body = client.get("/api/audit?limit=100", headers=AUTH).json()
    assert body["count"] >= before + 1
    newest = body["rows"][0]
    assert newest["actor"] == "admin"
    assert newest["action"] == "post"
    assert newest["entity"] == "followups"
    assert newest["request_id"], "the row must carry the request id it was written under"
    assert "ip" in newest, "the row must record where the write came from"


def test_every_response_carries_a_content_security_policy(client):
    r = client.get("/api/health")
    policy = r.headers.get("content-security-policy", "")
    assert "default-src 'self'" in policy, policy
    assert "frame-ancestors 'none'" in policy, policy


def test_health_names_the_database_it_reads(client):
    body = client.get("/api/health").json()
    assert body["database_engine"] in ("postgres", "sqlite")
    assert "database_host" in body, body
    if body["database_engine"] == "sqlite":
        assert body["database_host"].endswith(".db"), body


def test_health_reports_the_commit_this_build_runs(client, monkeypatch):
    monkeypatch.setenv("VERCEL_GIT_COMMIT_SHA", "0123456789abcdef0123456789abcdef01234567")
    body = client.get("/api/health").json()
    assert body.get("commit") == "0123456789abcdef0123456789abcdef01234567", body
