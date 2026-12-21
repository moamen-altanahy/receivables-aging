# Technical decisions — Receivables Aging

Format: what was chosen, what was rejected, why, and what it costs. The file that carries each decision
is named so the reader can check it.

## D-001 — The aging model is stated, not implied

**Chosen.** Invoice date is the order purchase date, settlement is delivery on or before the as-of date,
terms are 15/30/45/60 days chosen by the user. The page states all three (`app/ui.py`, the README).
**Rejected.** Guessing a payment date or a terms value to look like a real receivables book.
**Why.** The dataset has no due dates and no payment dates. Inventing them would make every bucket a
fiction that looks precise.
**Cost.** The aging answers "what would be overdue under these terms", not "what is overdue", and a
reader has to understand that before trusting the number.

## D-002 — The priority score is amount × days overdue, not a weighted model

**Chosen.** `priority = amount × overdue days`, computed in `app/logic.py`.
**Rejected.** A learned or multi-factor score (credit score, customer history, past collection rate).
**Why.** One multiplication a collector can verify on the back of an envelope beats a score nobody can
reproduce. It puts the big and the old at the top, which is the question the screen is asked.
**Cost.** A large invoice that is one day late outranks a small one that is 120 days late, and the score
ignores whether the customer has ever paid.

## D-003 — Re-age on read, never store buckets

**Chosen.** Buckets, KPIs and the priority list are computed from `orders` plus the chosen terms at read
time; changing terms or the as-of date re-ages the whole book.
**Rejected.** A materialised aging table refreshed on write.
**Why.** Terms and the as-of date are inputs, not facts. A stored bucket would be wrong the moment either
changes, and the screen would then contradict the filters that produced it.
**Cost.** Each read does the arithmetic over 54,011 orders; the measured p95 is on the status page
(130.3 ms in the CI load test).

## D-004 — One SQL dialect for Postgres and SQLite

**Chosen.** `app/db.py` runs the same `?`-placeholder statements on Postgres (Neon) and SQLite (tests).
**Rejected.** A Postgres-only test setup.
**Why.** The aging rules are what must be tested, and `pytest -q` should work with nothing installed.
**Cost.** No engine-specific SQL, and each new query is checked on both engines.

## D-005 — Follow-ups are a table with an audit row, not a note field

**Chosen.** `POST /api/followups` writes one row per action (call, reminder, hold, collected, write-off)
and an `audit_log` row with actor and request id; `GET /api/followups` lists them.
**Rejected.** A free-text note column on the order.
**Why.** "Who chased this, when, and what happened" is the record a collections team is judged on, and it
has to be one row per attempt, not an overwritten string.
**Cost.** One more table, and the follow-up list grows with activity.

## D-006 — The write budget is in-process

**Chosen.** A rolling window per client address in `app/hardening.py`, limit from `RATE_LIMIT`.
**Rejected.** Redis counters.
**Why.** The budget exists to stop a script filling the database; a dependency and an account for that is
not worth it.
**Cost.** Per instance on a serverless host, which is written down rather than hidden.

## D-007 — The status numbers are a file CI writes

**Chosen.** `scripts/status_report.py` reads coverage, pytest, load and drill output and writes
`status.json`; `/status` renders it, `/status.json` serves it, CI commits it back.
**Rejected.** Typed numbers.
**Why.** The page has to describe the run that produced the deployment.
**Cost.** CI needs write permission, and the status commit itself deploys.

## D-006 — search_path stays at the server default

**Chosen:** connect to Postgres without a startup `options` parameter.
**Rejected:** pinning `search_path=public` through `options="-c search_path=public"`.
**Why:** the deployed database is Neon through its PgBouncer pooler, which rejects a `search_path`
startup parameter outright ("unsupported startup parameter in options: search_path"). The pin would
have turned every health check and every query into a connection error on the live deployment, and a
session-level `SET` instead would leak onto other clients' pooled connections. The schema is owned by
the app and there is no second schema to shadow `public`, so the default is the safer setting here.
Found by running the integration suite against the staging database, not by reading the code.

## Limits of the free tier

- No staging deployment with its own database.
- In-process write budget, per instance.
- Cold starts on the free plan.
- Free Neon Postgres has no managed backup: the restore drill in CI plus a `pg_dump` is the story, in
  `docs/RUNBOOK.md`.
