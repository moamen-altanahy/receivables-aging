# Runbook — Receivables Aging

## 1. Check the service

```bash
curl -s https://receivables-aging.vercel.app/api/health | jq .
curl -s https://receivables-aging.vercel.app/status.json | jq '.tests, .coverage.lines, .load.p95Ms'
```

`/api/health` checks the database and answers 503 when it cannot reach it. `/status.json` is the file the
last CI run wrote; `runUrl` in it links to that run.

## 2. Run it locally

```bash
pip install -r requirements.txt
python -m app.seed data/olist_2018_orders.csv     # loads 54,011 orders
uvicorn app.main:app --reload                     # http://127.0.0.1:8000
```

With `DATABASE_URL` set the same commands write to Postgres instead of SQLite.

## 3. Environment

| Variable | Meaning |
| --- | --- |
| `DATABASE_URL` | Postgres connection string (Neon in production). Unset means SQLite |
| `RATE_LIMIT` | writes per client in the rolling window; CI raises it |
| `APP_VERSION` | reported on `/api/health` and in the logs |
| `BASE_URL` | where `tests/e2e.py` sends its requests (CI sets `http://127.0.0.1:3000`) |

## 4. Tests, the way CI runs them

```bash
python -m app.seed
coverage run -m pytest -q --junitxml=junit.xml
coverage json -o coverage.json
uvicorn app.main:app --host 127.0.0.1 --port 3000 &
BASE_URL=http://127.0.0.1:3000 python tests/e2e.py
LOAD_URL=http://127.0.0.1:3000/api/health LOAD_REQUESTS=300 LOAD_CONCURRENCY=15 node scripts/load-test.mjs
node scripts/backup-restore-drill.mjs
python scripts/status_report.py --coverage coverage.json --junit junit.xml \
  --load load-results.json --e2e e2e.log --out status.json
```

## 5. Deploy

Push to `main`: GitHub Actions runs the pipeline, Vercel builds the same commit with the Python runtime.
`DATABASE_URL` and `RATE_LIMIT` live in the Vercel project. CI commits the fresh `status.json` back, and
that commit is the deployment that carries the numbers of the run.

## 6. Rollback

Revert the commit on `main` and push; Vercel redeploys the previous build. Data lives in Neon, so a
rollback does not touch it, and `app/db.py` only creates tables — it never drops one.

## 7. Backup and restore

```bash
node scripts/backup-restore-drill.mjs                  # dump → scratch DB → compare → drop
pg_dump "$DATABASE_URL" -Fc > aging-$(date +%F).dump
pg_restore -d "$DATABASE_URL" --clean --if-exists aging-$(date +%F).dump
```

The drill compares four tables and fails the build when the counts differ; `drill.ok` on `/status` is its
result.

## 8. Seed

`python -m app.seed data/olist_2018_orders.csv` loads 2018 orders from the Olist dataset: 54,011 orders
worth R$ 8,646,231.37, of which 1,233 worth R$ 193,118.83 are open at 2018-10-18 and 889 of those are more
than 90 days old. `data/SOURCE.md` records the join and the columns kept.

## 9. When something looks wrong

1. `curl -s <base>/api/health | jq .` — a database failure shows here first.
2. `<base>/status.json` — the last green run, with the run link.
3. `X-Request-ID` from the header, then grep the logs for it.
4. `curl -s <base>/api/errors/summary` — client errors in the last 24 hours.
5. `GET /demo/audit` — the audit rows from the guided demo: proof that writes and the audit trail work.

| Symptom | Likely cause | What to do |
| --- | --- | --- |
| Empty aging table | the seed never ran, or `DATABASE_URL` is unset | seed, then reload |
| `429` on `POST /api/followups` | the write budget | wait; raise `RATE_LIMIT` only for a test run |
| Buckets look wrong | terms or the as-of date changed | both are inputs; check them before the data |
| Follow-up missing | it was written against an unknown order id | the API refuses it; check the response body |
| Slow first request | cold start on the free plan | expected |
