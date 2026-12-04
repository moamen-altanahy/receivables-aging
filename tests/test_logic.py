import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import logic
from app.seed import read_orders

AS_OF = date(2018, 12, 31)

ORDERS = [
    # purchased 60 days before AS_OF, never delivered -> 30 days overdue on 30-day terms
    {"order_id": "A", "customer_state": "SP", "customer_city": "sao paulo", "status": "shipped",
     "payment_type": "credit_card", "purchase_date": "2018-11-01", "delivered_date": "", "estimated_date": "2018-11-20",
     "amount": 100.0},
    # delivered on time -> settled
    {"order_id": "B", "customer_state": "RJ", "customer_city": "rio", "status": "delivered",
     "payment_type": "boleto", "purchase_date": "2018-11-15", "delivered_date": "2018-11-25", "estimated_date": "2018-11-28",
     "amount": 200.0},
    # purchased 5 days before AS_OF, not delivered -> not due yet
    {"order_id": "C", "customer_state": "SP", "customer_city": "campinas", "status": "processing",
     "payment_type": "voucher", "purchase_date": "2018-12-26", "delivered_date": "", "estimated_date": "2019-01-10",
     "amount": 50.0},
]


def test_due_date_follows_terms():
    aged = logic.age_order(ORDERS[0], AS_OF, 30)
    assert aged["due_date"] == "2018-12-01"
    assert aged["days_overdue"] == 30


def test_settled_order_is_not_overdue():
    aged = logic.age_order(ORDERS[1], AS_OF, 30)
    assert aged["settled"] is True
    assert aged["days_overdue"] == 0
    assert aged["bucket"] == "settled"


def test_not_yet_due_order():
    aged = logic.age_order(ORDERS[2], AS_OF, 30)
    assert aged["settled"] is False
    assert aged["days_overdue"] < 0
    assert aged["bucket"] == "current"
    assert aged["priority"] == 0.0


def test_bucket_boundaries():
    assert logic.bucket_for(0) == "current"
    assert logic.bucket_for(1) == "d1_30"
    assert logic.bucket_for(30) == "d1_30"
    assert logic.bucket_for(31) == "d31_60"
    assert logic.bucket_for(60) == "d31_60"
    assert logic.bucket_for(61) == "d61_90"
    assert logic.bucket_for(90) == "d61_90"
    assert logic.bucket_for(91) == "d90plus"


def test_priority_is_amount_times_overdue_days():
    aged = logic.age_order(ORDERS[0], AS_OF, 30)
    assert aged["priority"] == 3000.0


def test_report_totals_and_ordering():
    report = logic.aging_report(ORDERS, AS_OF, 30)
    s = report["summary"]
    assert s["orders"] == 3
    assert s["settled"] == 1
    assert s["open"] == 2
    assert s["open_amount"] == 150.0
    assert s["overdue_amount"] == 100.0
    assert s["overdue_count"] == 1
    assert report["rows"][0]["order_id"] == "A"      # highest priority first
    assert s["collection_rate"] == 33.33


def test_terms_change_the_picture():
    short = logic.aging_report(ORDERS, AS_OF, 15)["summary"]
    long = logic.aging_report(ORDERS, AS_OF, 60)["summary"]
    assert short["overdue_count"] == 1
    assert long["overdue_count"] == 0


def test_followup_validation():
    assert not logic.validate_followup({"order_id": "A", "action": "telepathy"})["ok"]
    assert logic.validate_followup({"order_id": "A", "action": "call", "note": "وعد بالدفع"})["ok"]


def test_real_dataset():
    rows = read_orders()
    assert len(rows) == 54011
    total = round(sum(r["amount"] for r in rows), 2)
    assert total > 8_600_000
    report = logic.aging_report(rows, date(2018, 8, 30), 30)
    assert report["summary"]["orders"] == 54011
    assert report["summary"]["settled"] > 50000
    assert report["summary"]["open"] > 0
