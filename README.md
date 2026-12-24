# أعمار الفواتير وأولويات التحصيل — Receivables Aging and Collection Priorities

An aging workbench over a real invoice register: 54,011 orders from the Olist marketplace in
2018. Every invoice is aged against payment terms you choose, bucketed by days overdue, and
ranked by a collection priority of amount x days overdue, so the invoice worth chasing first
is the one at the top. Each follow-up you record is saved against the invoice.

**Live app:** <https://receivables-aging.vercel.app> · **API docs:** <https://receivables-aging.vercel.app/docs>

**فيديو عربي (دقيقتان):** [docs/walkthrough-video.mp4](docs/walkthrough-video.mp4) · **دراسة الحالة (عربي/إنجليزي):** [docs/case-study.pdf](docs/case-study.pdf)

**Two-minute Arabic walkthrough:** [docs/walkthrough-video.mp4](docs/walkthrough-video.mp4) · **One-page case study (Arabic + English):** [docs/case-study.pdf](docs/case-study.pdf)

## What it does

| Area | What you get |
| --- | --- |
| Aging buckets | Current, 1-30, 31-60, 61-90 and 90+ days, with the amount and the invoice count in each bucket. |
| Priority list | Open invoices ranked by amount x days overdue, with state, invoice date, due date and the days late. |
| Payment terms | 15, 30, 45 or 60 days; changing the terms re-ages the whole book and changes which invoices are overdue. |
| As-of date | Any date; the register is re-aged at that date, so you can see the book as it stood on any day in the period. |
| Follow-ups | Call, reminder, hold, collected or write-off, with a note, saved per invoice in Postgres and listed in their own tab. |
| Filters | Customer state and order status, applied server-side. |

## The aging model

```
invoice date = order purchase date            (from the dataset)
due date     = invoice date + terms            (terms are yours to choose)
settled      = delivered on or before the as-of date
open         = not settled
overdue days = as-of date - due date           (open invoices only)
bucket       = current | 1-30 | 31-60 | 61-90 | 90+
priority     = amount x overdue days
```

The dataset has no invoice due dates and no payment dates, so the model states what it uses:
purchase date as the invoice date, delivery as the settlement event, terms as your input. No
amount is invented; every value is a real order value from the source.

## Data

Olist Brazilian e-commerce public dataset (Kaggle): orders, order items, customers and
payments, filtered to orders placed in 2018. 54,011 orders worth R$ 8,646,231.37, of which
1,233 worth R$ 193,118.83 are still open at 2018-10-18, and 889 of those are more than 90 days
old. The join, the columns kept and the model are in [`data/SOURCE.md`](data/SOURCE.md).

## Architecture

```
browser (Arabic RTL UI) --> FastAPI (app/main.py) --> app/logic.py   aging, buckets, priority, validation
                                 |                        |
                                 +--> app/db.py ----------+--> Postgres (Neon) / SQLite (tests)
```

`app/logic.py` has no HTTP and no database: aging, bucketing, priority and follow-up
validation are pure functions, which is why the tests run without a server.

## Run it locally

```bash
pip install -r requirements.txt
python -m app.seed data/olist_2018_orders.csv
uvicorn app.main:app --reload
```

## Tests

```bash
pytest -q
```

Nine checks: the due date follows the terms, a delivered order is not overdue, an invoice
inside its terms is not yet due, every bucket boundary (1, 30, 31, 60, 61, 90, 91), priority =
amount x days, report totals and ordering, that changing terms changes the overdue count,
follow-up validation, and the shape of the real dataset.

## API

| Endpoint | What it returns |
| --- | --- |
| `GET /api/health` | order count, date range, total value |
| `GET /api/aging?as_of=&terms=&state=&status=` | summary, buckets, state totals, priority rows |
| `GET /api/order/{order_id}?as_of=&terms=` | one aged invoice and its follow-ups |
| `GET /api/orders?q=` | order search |
| `GET /api/followups` | recorded follow-ups |
| `POST /api/followups` | record a follow-up against an invoice |

## Data and deployment

The public demo runs on its own Neon project, separate from the staging database, so visitor
traffic and staging work never share a quota or a dataset. The register is loaded with
`python -m app.seed data/olist_2018_orders.csv` (54,011 orders); re-running it drops and rebuilds
the table. Read endpoints under `/api/` are cached at the CDN for five minutes, except
`/api/health`, `/api/status` and the follow-up endpoints, which are always live.
