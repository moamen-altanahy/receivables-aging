# Case study: Receivables aging and collection priorities

**Live.** <https://receivables-aging.vercel.app> · **Status.** <https://receivables-aging.vercel.app/status> · **Guided demo.** <https://receivables-aging.vercel.app/demo> ·
**Code.** <https://github.com/moamen-altanahy/receivables-aging>

## The problem

A finance team chases the invoices it remembers. Aging buckets live in a spreadsheet that is rebuilt every month, and the question that matters - who do I call first - is answered by whoever shouts loudest.

## What was built

An aging workbench over a real invoice register: every invoice aged against payment terms you choose, bucketed by days overdue, and ranked by amount times days overdue so the invoice worth chasing first is at the top. Each follow-up is recorded against the invoice.

## How it is put together

FastAPI on a Vercel Python function, PostgreSQL, one HTML page, CI on GitHub Actions. The detail is in `docs/ARCHITECTURE.md`, and every decision a reader would question is in
`docs/DECISIONS.md`.

## The hard parts, and what was done about them

1. **The health check was the slowest endpoint.** It summed 54,011 orders on every call and put p95 at 304.6 ms, worse than the reports it was meant to watch. It now does a liveness query and caches the register totals for a minute.
2. **Aging that drifted with the clock.** Buckets computed from 'today' gave different answers in tests run at different hours. The as-of date is an explicit parameter, defaulted to the newest invoice date, so the same data always produces the same buckets.

## Results, measured

The status page at `https://receivables-aging.vercel.app/status` carries the live figures and the link to the run that produced
them: the test count and the coverage the runner printed, the last CI run, the measured p95 from the
load test, the health check, and the restore drill that compared row counts table by table.

## Seed data

54,011 orders from a real 2018 marketplace register, loaded by a seed script; the empty-register and invalid-terms cases are covered by tests.

## What is deliberately not there

No user accounts on the three analysis apps: the data is a published register, and a login would add
personal data without adding anything a visitor needs. The rate limiter counts per warm serverless
instance, not globally, because a shared store is a dependency the free tier does not provide. There
are no managed database backups: the restore drill in CI plus a `pg_dump` export is the backup story,
and it is written down in `docs/RUNBOOK.md` rather than implied.
