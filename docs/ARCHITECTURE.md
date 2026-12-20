# Architecture — Receivables Aging and Collection Priorities

**What it is.** An aging workbench over a real invoice register: 54,011 Olist marketplace orders from
2018. Each invoice is aged against payment terms you choose, bucketed by days overdue, and ranked by a
collection priority of amount × days overdue, so the invoice worth chasing first is at the top. A
follow-up you record (call, reminder, hold, collected, write-off) is saved against the invoice.

**Live.** https://receivables-aging.vercel.app · **API docs.** https://receivables-aging.vercel.app/docs ·
**Health.** https://receivables-aging.vercel.app/api/health · **Status.** https://receivables-aging.vercel.app/status ·
**Code.** https://github.com/moamen-altanahy/receivables-aging

## Components

| Layer | Technology | Why |
| --- | --- | --- |
| API | FastAPI on Python 3.11 (`app/main.py`) | a small surface with OpenAPI, next to the rules it serves |
| Aging rules | `app/logic.py`, no HTTP and no database | buckets, priority, terms and validation are testable without a server |
| Data | `app/db.py`: Postgres in production, SQLite in tests, one `?`-placeholder dialect | the suite runs on a laptop with nothing installed |
| Hardening | `app/hardening.py`: request id, timing, security headers, gzip, one JSON error shape, write budget | applied to every route once |
| Status and health | `app/portfolio_kit.py`: `/status`, `/api/health`, `/api/errors`, `/api/errors/summary` | the numbers page is part of the app |
| UI | server-rendered HTML from `app/ui.py`, Arabic RTL | one deploy unit, works on a phone |
| Hosting | Vercel Python runtime; Neon Postgres through `DATABASE_URL` | the repo is the deployment; the database outlives it |

## The aging model

```
invoice date = order purchase date      (from the dataset)
due date     = invoice date + terms     (15, 30, 45 or 60 days, chosen in the UI)
settled      = delivered on or before the as-of date
overdue days = as-of date - due date    (open invoices only)
bucket       = current | 1-30 | 31-60 | 61-90 | 90+
priority     = amount × overdue days
```

The dataset has no invoice due dates and no payment dates, so the model states what it uses: purchase
date as the invoice date, delivery as the settlement event, terms as the user's input. No amount is
invented; every value is an order value from the source.

## Data model

| Table | Carries |
| --- | --- |
| `orders` | one row per order: purchase and delivery dates, customer state, status, amount, items |
| `followups` | one row per follow-up: the order, the action (call, reminder, hold, collected, write-off), the note, when it was recorded |
| `audit_log` | every follow-up written, with actor and request id |
| `error_events` | browser and server errors with the request id |

Invariants: a follow-up must name a real order and a known action; the aging and the priority are
computed at read time from the orders and the chosen terms, never stored, so changing the terms
re-ages the whole book; the CSV export and the table come from the same function.

## Routes

- `GET /` the app; `GET /api/health`; `GET /status`; `GET /status.json`
- `GET /api/aging` (buckets, priority list, KPIs), `GET /api/aging.csv`
- `GET /api/orders`, `GET /api/states`, `GET /api/order/{order_id}`
- `GET /api/followups`, `POST /api/followups`
- `POST /api/errors`, `GET /api/errors/summary`
- guided demo: `GET /demo`, `GET /demo/refuse`, `POST /demo/write`, `GET /demo/audit`, `GET /demo/limited`

## Where the numbers on the status page come from

`.github/workflows/ci.yml` starts Postgres 16, loads the seed, runs the suite with coverage, starts the
app, runs `tests/e2e.py`, `scripts/load-test.mjs` (300 requests, concurrency 15, p95 budget 2000 ms) and
`scripts/backup-restore-drill.mjs`, then `scripts/status_report.py` writes `status.json`. The app serves
it at `/status.json` and renders `/status`; CI commits the file back to `main`.

## Known limits

- No staging deployment with its own database.
- The write budget is in process memory, so each serverless instance counts on its own.
- Cold start on the free plan.
- The model ages by delivery date because the dataset has no payment date; a real register would use the
  payment date, and the assumption is stated on the page.
