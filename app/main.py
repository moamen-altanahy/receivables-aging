"""FastAPI app: receivables aging and follow-up priorities over a real order register."""
import csv
import io
import uuid
from datetime import date, datetime, timedelta, timezone

from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel

from . import logic
from . import hardening
from . import demo
from . import portfolio_kit
from . import perf
from .db import Database, init_db
from .ui import PAGE
from fastapi.middleware.gzip import GZipMiddleware
from pathlib import Path

app = FastAPI(title="أعمار الفواتير وأولويات التحصيل", docs_url="/docs", redoc_url=None)


# Fluid CPU is spent on every request that reaches a function. The portfolio and our own monitors
# ask these two endpoints the same question over and over, and the answer is the same for minutes,
# so let the edge answer it instead of waking a function: a cached response is no CPU at all.
_CACHEABLE = ("/api/status", "/api/health")


@app.middleware("http")
async def cache_the_status_answers(request, call_next):
    response = await call_next(request)
    if request.method == "GET" and request.url.path in _CACHEABLE and response.status_code == 200:
        response.headers["Cache-Control"] = "public, s-maxage=300, stale-while-revalidate=600"
    return response

# The dashboard's browser code is TypeScript compiled to app/static; the page loads it as a module.
_STATIC = Path(__file__).resolve().parent / "static"
if _STATIC.is_dir():
    app.mount("/static", StaticFiles(directory=str(_STATIC)), name="static")

_WRITE_LIMITER = hardening.WindowLimiter(limit=20, window_seconds=3600)
hardening.install(app, write_limiter=_WRITE_LIMITER, write_paths=("/api/followups",))
# JSON logs, the /status page, the error sink and the audit log
portfolio_kit.init(app, query=lambda sql, params=(): db().query(sql, params), execute=lambda sql, params=(): db().execute(sql, params), app_name='receivables-aging', name_ar='أعمار الفواتير وأولويات التحصيل', status_path='/api/status', perf=perf.report)
demo.install(app, query=lambda sql, params=(): db().query(sql, params), audit=lambda q, **kw: portfolio_kit.audit(lambda sql, p=(): db().execute(sql, p), **kw), app_name='receivables-aging', transaction=lambda: db().transaction())
app.add_middleware(GZipMiddleware, minimum_size=600)
# times every /api request in this process, so /api/status can publish a p95 the app measured
app.add_middleware(perf.TimingMiddleware)
_db = None


def db():
    global _db
    if _db is None:
        _db = Database()
        init_db(_db)
    return _db


@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE


# The counts below are a full scan of 54,011 orders, so they are cached for a minute:
# a health check must measure the service, not the size of the register.
_HEALTH = {"at": 0.0, "row": None}


def _health_counts():
    import time as _time

    now = _time.time()
    if _HEALTH["row"] is not None and now - _HEALTH["at"] < 60:
        return _HEALTH["row"]
    row = db().query("SELECT COUNT(*) AS n, MIN(purchase_date) AS first_day, MAX(purchase_date) AS last_day,"
                     " SUM(amount) AS total FROM orders")[0]
    _HEALTH.update({"at": now, "row": row})
    return row


@app.get("/api/health")
def health():
    # A cheap liveness query first, so a dead database still fails fast and loudly: the health
    # check has to open a connection, not describe one.
    try:
        db().query("SELECT 1")
        row = _health_counts()
    except Exception as exc:  # noqa: BLE001
        return JSONResponse({"status": "degraded", "database_engine": None,
                             "error": str(exc)[:200]}, status_code=503)
    engine, host = _engine()
    return {"status": "ok", "orders": int(row["n"]), "first_day": row["first_day"],
            "last_day": row["last_day"], "total": round(float(row["total"] or 0), 2),
            "database_engine": engine, "database_host": host,
            "commit": __import__("os").environ.get("VERCEL_GIT_COMMIT_SHA") or __import__("os").environ.get("GIT_COMMIT") or None}


def _engine():
    """Name the engine and host the report actually reads, so a fallback cannot pass as Postgres."""
    import os as _os
    from urllib.parse import urlparse

    handle = db()
    if getattr(handle, "pg", False):
        try:
            return "postgres", (urlparse(handle.url).hostname or "")
        except Exception:
            return "postgres", ""
    return "sqlite", _os.path.basename(getattr(handle, "sqlite_path", "") or "")


def default_as_of():
    row = db().query("SELECT MAX(purchase_date) AS last_day FROM orders")[0]
    # an empty table used to raise here and turn the whole report into a 500
    if not row or not row["last_day"]:
        return date.today()
    last = logic.parse_date(row["last_day"])
    return last + timedelta(days=1)


def _orders_query(state: str = "", status: str = ""):
    """The orders query with the filters in SQL, where an index can answer them.

    It used to read the whole register and filter the list in Python, which moved 54,000 rows over
    the wire on every request and could not use an index. Same rows, same order, less work.
    """
    clauses, params = [], []
    if status:
        clauses.append("status = ?")
        params.append(status)
    if state:
        clauses.append("customer_state = ?")
        params.append(state)
    sql = "SELECT * FROM orders"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    return sql + " ORDER BY purchase_date", tuple(params)


@app.get("/api/aging")
def aging(as_of: str = "", terms: int = 30, state: str = "", status: str = "", limit: int = 50, section: str = ""):
    as_of_date = logic.parse_date(as_of) if as_of else default_as_of()
    sql, params = _orders_query(state, status)
    orders = db().query(sql, params)
    report = logic.aging_report(orders, as_of_date, terms)
    payload = {
        "as_of": report["as_of"],
        "terms_days": report["terms_days"],
        "summary": report["summary"],
        "buckets": report["buckets"],
        "states": logic.state_summary(report["rows"])[:12],
        "rows": report["rows"][: max(1, min(limit, 200))],
        "open_total": len(report["rows"]),
    }
    try:
        return hardening.pick_section(payload, section)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


def _csv_response(rows, name, columns=None):
    cols = columns or []
    for r in rows:
        for k in r:
            if k not in cols and not isinstance(r[k], (dict, list)):
                cols.append(k)
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
    return Response("\ufeff" + out.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="%s"' % name})


@app.get("/api/aging.csv")
def aging_csv(as_of: str = "", terms: int = 30, state: str = "", status: str = ""):
    as_of_date = logic.parse_date(as_of) if as_of else default_as_of()
    sql, params = _orders_query(state, status)
    orders = db().query(sql, params)
    report = logic.aging_report(orders, as_of_date, terms)
    return _csv_response(report["rows"], "aging-%s.csv" % report["as_of"])


@app.get("/api/orders")
def search_orders(q: str = "", limit: int = 20):
    rows = db().query("SELECT * FROM orders WHERE order_id LIKE ? ORDER BY purchase_date DESC LIMIT ?",
                      ("%" + q.strip() + "%", max(1, min(limit, 100))))
    return {"rows": rows}


@app.get("/api/states")
def states():
    rows = db().query("SELECT customer_state AS state, COUNT(*) AS n FROM orders GROUP BY customer_state ORDER BY n DESC")
    return {"rows": rows}


@app.get("/api/order/{order_id}")
def one_order(order_id: str, as_of: str = "", terms: int = 30):
    rows = db().query("SELECT * FROM orders WHERE order_id = ?", (order_id,))
    if not rows:
        raise HTTPException(status_code=404, detail="فاتورة غير موجودة")
    as_of_date = logic.parse_date(as_of) if as_of else default_as_of()
    aged = logic.age_order(rows[0], as_of_date, terms)
    notes = db().query("SELECT * FROM followups WHERE order_id = ? ORDER BY created_at DESC", (order_id,))
    for n in notes:
        n["action_label"] = logic.ACTION_LABELS.get(n["action"], n["action"])
    return {"order": aged, "followups": notes}


class FollowupIn(BaseModel):
    order_id: str
    action: str
    note: str = ""


@app.post("/api/followups")
def create_followup(payload: FollowupIn):
    data = payload.model_dump()
    result = logic.validate_followup(data)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["errors"])
    row = db().query("SELECT order_id FROM orders WHERE order_id = ?", (data["order_id"],))
    if not row:
        raise HTTPException(status_code=404, detail="فاتورة غير موجودة")
    fid = uuid.uuid4().hex[:16]
    db().execute("INSERT INTO followups (id, order_id, action, note, created_at) VALUES (?, ?, ?, ?, ?)",
                 (fid, data["order_id"], result["action"], result["note"],
                  datetime.now(timezone.utc).isoformat(timespec="seconds")))
    return {"ok": True, "id": fid}


@app.get("/api/followups")
def followups():
    rows = db().query("SELECT f.*, o.amount, o.customer_state FROM followups f LEFT JOIN orders o"
                      " ON o.order_id = f.order_id ORDER BY f.created_at DESC LIMIT 100")
    for r in rows:
        r["action_label"] = logic.ACTION_LABELS.get(r["action"], r["action"])
    return {"rows": rows}
