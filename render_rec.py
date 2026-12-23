import json, subprocess, tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)
payload = json.loads(c.get("/api/status").text)
payload["ci"] = dict(payload.get("ci") or {}, load={"p95Ms": 159.8, "p50Ms": 88.1, "requests": 300, "concurrency": 15, "errors": 0})
payload["perf"] = {"server": {"requests": 4, "p50Ms": 41.2, "p95Ms": 96.4, "firstRequestMs": 2134.3,
                              "firstRequestPath": "/api/status", "window": 500, "errors": 0,
                              "measuredBy": "the app itself, per instance"}}
w = Path(tempfile.mkdtemp())
(w / "page.html").write_text(c.get("/status").text, encoding="utf-8")
(w / "payload.json").write_text(json.dumps(payload), encoding="utf-8")
r = subprocess.run(["node", "tests/status_page_harness.mjs", str(w / "page.html"), str(w / "payload.json")],
                   capture_output=True, text=True)
out = json.loads(r.stdout.strip().splitlines()[-1])
print("badge:", out.get("badge"), "| sections:", out.get("rendered"))
print("SECTION5:", out["texts"][4])
