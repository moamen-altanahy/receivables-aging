# The star schema, exported from the database

Written by `scripts/export_star.py`, which reads the same table the dashboard queries:

    python -m scripts.export_star            # writes data/star/
    python -m scripts.export_star --out /tmp/star

| file | grain | keys |
| --- | --- | --- |
| `fact_order.csv` | one order | `date_key` → `dim_date` (purchase), `delivered_date_key` and `estimated_date_key` → `dim_date`, `state` → `dim_state`, `status` → `dim_status`, `payment_type` → `dim_payment`; value, freight, items, days to deliver and a delivered-late flag |
| `fact_followup.csv` | one follow-up on an order | `order_id` → `fact_order`, `date_key` → `dim_date`. Empty until someone records a follow-up, and it carries its header so a BI tool still sees the columns |
| `dim_date.csv` | one date any order or follow-up refers to | `date_key`, with its year and month |
| `dim_state.csv` | one customer state | `state` |
| `dim_status.csv` | one order status | `status` |
| `dim_payment.csv` | one payment type | `payment_type` |

In Power BI: relate `fact_order` to each dimension on its key. The aging buckets, the value
outstanding per state, the late-delivery share and the cash by payment type are then one pivot
against the same slicers, which is what the dashboard does with SQL.

Counts from the published Olist orders file, not a sample: 54,011 orders over 280 dates, 27 states,
7 statuses, 5 payment types.
