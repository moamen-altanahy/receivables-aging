"""The star schema is exported from the database, and its keys hold."""
import csv
from pathlib import Path

import pytest

from app.db import Database
from scripts.export_star import export


@pytest.fixture()
def exported(tmp_path):
    return export(Database(), tmp_path), tmp_path


def _read(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_the_export_writes_one_row_per_row_in_the_database(exported):
    counts, _ = exported
    db = Database()
    assert counts["fact_order"] == db.query("SELECT COUNT(*) AS n FROM orders")[0]["n"]
    assert counts["fact_followup"] == db.query("SELECT COUNT(*) AS n FROM followups")[0]["n"]
    assert counts["dim_state"] == db.query(
        "SELECT COUNT(DISTINCT customer_state) AS n FROM orders WHERE customer_state IS NOT NULL")[0]["n"]
    assert counts["dim_status"] == db.query("SELECT COUNT(DISTINCT status) AS n FROM orders")[0]["n"]


def test_every_fact_key_has_its_dimension_row(exported):
    _, path = exported
    dates = {r["date_key"] for r in _read(path / "dim_date.csv")}
    states = {r["state"] for r in _read(path / "dim_state.csv")}
    statuses = {r["status"] for r in _read(path / "dim_status.csv")}
    payments = {r["payment_type"] for r in _read(path / "dim_payment.csv")}

    orders = _read(path / "fact_order.csv")
    assert orders, "the order fact is empty"
    assert {r["date_key"] for r in orders} <= dates
    assert {r["state"] for r in orders} <= states
    assert {r["status"] for r in orders} <= statuses
    assert {r["payment_type"] for r in orders} <= payments
    for row in orders:
        if row["delivered_date_key"]:
            assert row["delivered_date_key"] in dates
        if row["estimated_date_key"]:
            assert row["estimated_date_key"] in dates


def test_the_fact_carries_what_an_aging_review_needs(exported):
    _, path = exported
    header = _read(path / "fact_order.csv")[0].keys()
    for col in ("date_key", "status", "amount", "days_to_deliver", "delivered_late"):
        assert col in header, f"fact_order is missing {col}"


def test_no_value_came_back_as_a_python_bytes_literal(exported):
    counts, path = exported
    for name in counts:
        for row in _read(path / f"{name}.csv"):
            for value in row.values():
                assert not value.startswith("b'") and not value.startswith('b"'), f"{name}.csv carries {value!r}"


def test_the_committed_files_have_the_columns_the_export_writes(exported):
    """A row count moves as the register grows; the shape is what has to stay true."""
    counts, path = exported
    committed = Path(__file__).resolve().parents[1] / "data" / "star"
    def header(file):
        with open(file, newline="", encoding="utf-8") as fh:
            return next(csv.reader(fh))

    for name in counts:
        assert header(committed / f"{name}.csv") == header(path / f"{name}.csv"), f"data/star/{name}.csv has the wrong columns"
