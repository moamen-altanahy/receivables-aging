"""Export the aging dashboard's star schema from the database, as CSV a BI tool can load.

The register is already in the database (app/seed.py loads the published orders file into it); this
writes it out as a star: a fact per order, and a dimension per thing you filter by. Nothing here is
typed by hand.

    python -m scripts.export_star            # writes data/star/
    python -m scripts.export_star --out /tmp/star
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:  # so `python scripts/export_star.py` works as well as -m
    sys.path.insert(0, str(ROOT))

from app.db import Database  # noqa: E402

DEFAULT_OUT = ROOT / "data" / "star"

# Dimensions first, then the facts that point at them. Each dimension is written from what the
# facts reference, so the model never carries a key with no row behind it.
FILES: list[tuple[str, str]] = [
    ("dim_date", """
        SELECT d AS date_key,
               CAST(NULLIF(SUBSTR(d, 1, 4), '') AS INTEGER) AS year,
               CAST(NULLIF(SUBSTR(d, 6, 2), '') AS INTEGER) AS month_num
        FROM (SELECT purchase_date AS d FROM orders WHERE purchase_date IS NOT NULL
              UNION SELECT delivered_date FROM orders WHERE delivered_date IS NOT NULL
              UNION SELECT estimated_date FROM orders WHERE estimated_date IS NOT NULL
              UNION SELECT SUBSTR(created_at, 1, 10) FROM followups) AS dates
        ORDER BY 1
    """),
    ("dim_state", "SELECT DISTINCT customer_state AS state FROM orders WHERE customer_state IS NOT NULL ORDER BY 1"),
    ("dim_status", "SELECT DISTINCT status FROM orders WHERE status IS NOT NULL ORDER BY 1"),
    ("dim_payment", "SELECT DISTINCT payment_type FROM orders WHERE payment_type IS NOT NULL ORDER BY 1"),
    ("fact_order", """
        SELECT o.order_id, o.purchase_date AS date_key, o.delivered_date AS delivered_date_key,
               o.estimated_date AS estimated_date_key, o.customer_state AS state, o.customer_city,
               o.status, o.payment_type, o.items, o.price, o.freight, o.amount
        FROM orders o ORDER BY o.purchase_date, o.order_id
    """),
    ("fact_followup", """
        SELECT f.id AS followup_id, f.order_id, SUBSTR(f.created_at, 1, 10) AS date_key,
               f.action
        FROM followups f ORDER BY f.created_at, f.id
    """),
]


def _cell(value):
    """A driver can hand back bytes on a database whose encoding it cannot read; CSV needs text."""
    return value.decode("utf-8", "replace") if isinstance(value, bytes) else value


# A table that happens to be empty still gets its header, so a BI tool sees the columns and not a
# broken file. These are the headers for the files that can legitimately hold no rows.
EMPTY_HEADERS = {
    "fact_followup": ["followup_id", "order_id", "date_key", "action"],
}


def _days_between(start, end):
    """Whole days between two ISO dates, or None. Computed here, not in SQL: SQLite and Postgres
    spell date arithmetic differently, and this has to answer the same on both."""
    if not start or not end:
        return None
    from datetime import date

    try:
        return (date.fromisoformat(str(end)[:10]) - date.fromisoformat(str(start)[:10])).days
    except ValueError:
        return None


def export(db: Database, out: Path) -> dict:
    """Write every file above and return the row count written for each."""
    out.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    for name, sql in FILES:
        rows = db.query(sql)
        if name == "fact_order":
            for row in rows:
                row["days_to_deliver"] = _days_between(row.get("date_key"), row.get("delivered_date_key"))
                row["delivered_late"] = int(
                    bool(row.get("delivered_date_key") and row.get("estimated_date_key")
                         and str(row["delivered_date_key"]) > str(row["estimated_date_key"]))
                )
        with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            if rows:
                writer.writerow(list(rows[0].keys()))
                for row in rows:
                    writer.writerow([_cell(row[k]) for k in rows[0].keys()])
            elif name in EMPTY_HEADERS:
                writer.writerow(EMPTY_HEADERS[name])
        counts[name] = len(rows)
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export the receivables star schema as CSV")
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args(argv)
    counts = export(Database(), Path(args.out))
    for name, n in counts.items():
        print(f"{name}: {n} rows")
    if not counts.get("fact_order"):
        print("no orders: the database is empty", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
