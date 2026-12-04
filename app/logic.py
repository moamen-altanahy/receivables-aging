"""Aging logic for an invoice register. Pure functions: no HTTP, no database.

Model, stated in the app footer and the README:
  invoice date  = the order purchase date recorded in the dataset
  due date      = invoice date + payment terms (default 30 days, adjustable in the UI)
  settlement    = the delivery date, because a marketplace order is only complete and
                  collectable once the customer receives it
  open          = not settled on or before the as-of date
  overdue days  = as-of date - due date, for open invoices only
  priority      = amount x overdue days, so a large old invoice outranks a small new one
"""
from datetime import date, datetime, timedelta

BUCKETS = [
    ("current", "غير مستحقة بعد", 0, 0),
    ("d1_30", "1-30 يوم", 1, 30),
    ("d31_60", "31-60 يوم", 31, 60),
    ("d61_90", "61-90 يوم", 61, 90),
    ("d90plus", "أكثر من 90 يوم", 91, 10 ** 6),
]


def parse_date(value):
    if not value:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    text = str(value)[:10]
    return datetime.strptime(text, "%Y-%m-%d").date()


def bucket_for(days_overdue):
    if days_overdue <= 0:
        return "current"
    for key, _label, low, high in BUCKETS:
        if low <= days_overdue <= high:
            return key
    return "d90plus"


def age_order(order, as_of, terms_days=30):
    purchase = parse_date(order["purchase_date"])
    due = purchase + timedelta(days=int(terms_days))
    delivered = parse_date(order.get("delivered_date"))
    settled = delivered is not None and delivered <= as_of
    days_open = (as_of - purchase).days
    overdue = 0 if settled else (as_of - due).days
    amount = round(float(order["amount"]), 2)
    return {
        "order_id": order["order_id"],
        "customer_state": order.get("customer_state") or "",
        "customer_city": order.get("customer_city") or "",
        "status": order.get("status") or "",
        "payment_type": order.get("payment_type") or "",
        "purchase_date": order["purchase_date"],
        "due_date": due.isoformat(),
        "delivered_date": order.get("delivered_date") or "",
        "amount": amount,
        "settled": settled,
        "days_open": days_open,
        "days_overdue": overdue if not settled else 0,
        "bucket": bucket_for(overdue) if not settled else "settled",
        "priority": round(amount * max(overdue, 0), 2),
    }


def aging_report(orders, as_of, terms_days=30):
    aged = [age_order(o, as_of, terms_days) for o in orders]
    open_rows = [r for r in aged if not r["settled"]]
    settled_rows = [r for r in aged if r["settled"]]
    totals = {key: {"bucket": key, "label": label, "count": 0, "amount": 0.0}
              for key, label, _l, _h in BUCKETS}
    for r in open_rows:
        b = totals[r["bucket"]]
        b["count"] += 1
        b["amount"] = round(b["amount"] + r["amount"], 2)
    open_amount = round(sum(r["amount"] for r in open_rows), 2)
    overdue_amount = round(sum(r["amount"] for r in open_rows if r["days_overdue"] > 0), 2)
    worst = max(open_rows, key=lambda r: r["days_overdue"], default=None)
    open_rows.sort(key=lambda r: r["priority"], reverse=True)
    return {
        "as_of": as_of.isoformat(),
        "terms_days": int(terms_days),
        "buckets": [totals[k] for k, _l, _a, _b in BUCKETS],
        "summary": {
            "orders": len(aged),
            "settled": len(settled_rows),
            "open": len(open_rows),
            "open_amount": open_amount,
            "overdue_amount": overdue_amount,
            "overdue_count": len([r for r in open_rows if r["days_overdue"] > 0]),
            "worst_days": worst["days_overdue"] if worst else 0,
            "worst_order": worst["order_id"] if worst else "",
            "collection_rate": round(len(settled_rows) / len(aged) * 100, 2) if aged else 0.0,
        },
        "rows": open_rows,
    }


def state_summary(rows):
    buckets = {}
    for r in rows:
        key = r["customer_state"] or "غير معروف"
        b = buckets.setdefault(key, {"state": key, "count": 0, "amount": 0.0, "overdue": 0.0})
        b["count"] += 1
        b["amount"] = round(b["amount"] + r["amount"], 2)
        if r["days_overdue"] > 0:
            b["overdue"] = round(b["overdue"] + r["amount"], 2)
    out = list(buckets.values())
    out.sort(key=lambda b: b["amount"], reverse=True)
    return out


def validate_followup(payload):
    errors = []
    action = (payload.get("action") or "").strip()
    if action not in ("call", "email", "hold", "paid", "writeoff"):
        errors.append("إجراء غير معروف")
    note = (payload.get("note") or "").strip()
    if len(note) > 500:
        errors.append("الملاحظة أطول من 500 حرف")
    if not payload.get("order_id"):
        errors.append("رقم الفاتورة مطلوب")
    return {"ok": not errors, "errors": errors, "action": action, "note": note}


ACTION_LABELS = {
    "call": "اتصال بالعميل",
    "email": "إرسال تذكير",
    "hold": "إيقاف التنفيذ",
    "paid": "تم التحصيل",
    "writeoff": "شطب",
}
