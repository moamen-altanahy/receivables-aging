"""Load the order register into the database.

    python -m app.seed data/olist_2018_orders.csv

Source: the Olist Brazilian e-commerce public dataset (Kaggle), orders placed in 2018.
See data/SOURCE.md for the columns, the join and the totals.
"""
import csv
import os
import sys

from .db import Database, init_db

CSV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "olist_2018_orders.csv")


def read_orders(path=CSV_PATH):
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rows.append({
                "order_id": row["order_id"],
                "customer_state": row["customer_state"],
                "customer_city": row["customer_city"],
                "status": row["status"],
                "payment_type": row["payment_type"],
                "purchase_date": row["purchase_date"],
                "delivered_date": row["delivered_date"],
                "estimated_date": row["estimated_date"],
                "items": int(float(row["items"] or 0)),
                "price": float(row["price"] or 0),
                "freight": float(row["freight"] or 0),
                "amount": float(row["amount"] or 0),
            })
    return rows


def seed(db, path=CSV_PATH):
    db.execute("DROP TABLE IF EXISTS orders")
    init_db(db)
    rows = read_orders(path)
    db.executemany(
        "INSERT INTO orders (order_id, customer_state, customer_city, status, payment_type, purchase_date,"
        " delivered_date, estimated_date, items, price, freight, amount) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [(r["order_id"], r["customer_state"], r["customer_city"], r["status"], r["payment_type"],
          r["purchase_date"], r["delivered_date"], r["estimated_date"], r["items"], r["price"],
          r["freight"], r["amount"]) for r in rows],
    )
    return len(rows)


def table_counts(db):
    """Every table the seed touched, with its row count, so the seed can be checked not assumed."""
    if db.pg:
        rows = db.query("SELECT table_name AS name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY 1")
    else:
        rows = db.query("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY 1")
    out = {}
    for row in rows:
        name = row["name"] if not isinstance(row, tuple) else row[0]
        try:
            n = db.query('SELECT COUNT(*) AS n FROM "' + name + '"')[0]["n"]
        except Exception:  # noqa: BLE001
            n = None
        out[name] = n
    return out


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else CSV_PATH
    database = Database()
    print(f"seeded {seed(database, path)} orders into {'postgres' if database.pg else database.sqlite_path}")
