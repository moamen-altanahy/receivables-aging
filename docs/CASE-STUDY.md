# Case study: Receivables aging and collection priorities

**Live.** <https://receivables-aging.vercel.app> · **Status.** <https://receivables-aging.vercel.app/status> ·
**Code.** <https://github.com/moamen-altanahy/receivables-aging>

The problem, the solution, the hard parts and the measured result are filled in from the deployment's
own status page; the numbers below come from the CI run that produced it.

## Results, measured

| Measure | Where it comes from |
| --- | --- |
| tests | `/status` — the pytest run |
| coverage | `/status` — the coverage report |
| p95 response time | `/status` — the load test |
| backup restore | the restore drill in CI, table by table |
| security | rate limits, security headers, audit log — `docs/DECISIONS.md` |
