"""Tiny database layer: Postgres in production, SQLite for local dev and tests.

The same SQL is written with `?` placeholders; on Postgres they are rewritten to `%s`.
Every query returns plain dicts so the logic layer never touches a driver object.
"""
import os
import sqlite3
from contextlib import contextmanager


class Database:
    def __init__(self, url=None, sqlite_path=None):
        self.url = url if url is not None else os.environ.get("DATABASE_URL", "")
        self.pg = self.url.startswith(("postgres://", "postgresql://"))
        self.sqlite_path = sqlite_path or os.environ.get("SQLITE_PATH", "aging.db")

    def _connect(self):
        if self.pg:
            import psycopg
            from psycopg.rows import dict_row

            return psycopg.connect(self.url, row_factory=dict_row, connect_timeout=15)
        con = sqlite3.connect(self.sqlite_path)
        con.row_factory = sqlite3.Row
        return con

    def _sql(self, sql):
        return sql.replace("?", "%s") if self.pg else sql

    def query(self, sql, params=()):
        con = self._connect()
        try:
            cur = con.cursor()
            cur.execute(self._sql(sql), params)
            # a statement with no result set (CREATE TABLE, for one) has nothing to fetch, and
            # psycopg raises rather than returning nothing: treat it as an empty answer
            if cur.description is None:
                con.commit()
                return []
            return [dict(row) for row in cur.fetchall()]
        finally:
            con.close()

    def execute(self, sql, params=()):
        con = self._connect()
        try:
            cur = con.cursor()
            cur.execute(self._sql(sql), params)
            con.commit()
        finally:
            con.close()


    @contextmanager
    def transaction(self):
        """One connection, committed at the end or rolled back on any error."""
        con = self._connect()
        try:
            yield _Tx(con, self._sql)
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def executemany(self, sql, rows):
        rows = list(rows)
        if not rows:
            return
        con = self._connect()
        try:
            cur = con.cursor()
            cur.executemany(self._sql(sql), rows)
            con.commit()
        finally:
            con.close()


SCHEMA = [
    """CREATE TABLE IF NOT EXISTS orders (
        order_id TEXT PRIMARY KEY,
        customer_state TEXT,
        customer_city TEXT,
        status TEXT,
        payment_type TEXT,
        purchase_date TEXT NOT NULL,
        delivered_date TEXT,
        estimated_date TEXT,
        items INTEGER,
        price DECIMAL(12,2) NOT NULL,
        freight DECIMAL(12,2) NOT NULL,
        amount DECIMAL(12,2) NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS followups (
        id TEXT PRIMARY KEY,
        order_id TEXT NOT NULL,
        action TEXT NOT NULL,
        note TEXT,
        created_at TEXT NOT NULL
    )""",
    """CREATE INDEX IF NOT EXISTS orders_purchase_date_idx ON orders (purchase_date)""",
    """CREATE INDEX IF NOT EXISTS orders_status_idx ON orders (status)""",
    """CREATE INDEX IF NOT EXISTS orders_state_idx ON orders (customer_state)""",
    # the aging report asks for one status in purchase-date order: without this it reads and sorts
    # the whole register. scripts/explain.py measures the difference and writes it to the status page.
    """CREATE INDEX IF NOT EXISTS orders_status_purchase_idx ON orders (status, purchase_date)""",
    """CREATE INDEX IF NOT EXISTS followups_order_idx ON followups (order_id)""",
]


def init_db(db):
    for statement in SCHEMA:
        db.execute(statement)


class _Tx:
    def __init__(self, con, sql):
        self.con = con
        self._sql = sql

    def execute(self, sql, params=()):
        cur = self.con.cursor()
        cur.execute(self._sql(sql), params)
        return cur
