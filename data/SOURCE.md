# Source of the data

`olist_2018_orders.csv` is built from the **Olist Brazilian e-commerce public dataset**.

- **Publisher:** Olist (São Paulo), published on Kaggle
- **Dataset:** *Brazilian E-Commerce Public Dataset by Olist*, 99,441 orders placed between 2016-09 and 2018-10
- **URL:** <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>
- **Copy used:** the CSV mirror at <https://github.com/olist/work-at-olist-data/tree/master/datasets> (`olist_orders_dataset.csv`, `olist_order_items_dataset.csv`, `olist_customers_dataset.csv`, `olist_order_payments_dataset.csv`)
- **Retrieved:** 2026-12-04
- **Currency:** Brazilian real (R$), as published

## How the extract was made

```python
orders   = pd.read_csv("olist_orders_dataset.csv", dtype=str)
items    = pd.read_csv("olist_order_items_dataset.csv", dtype=str)
customers= pd.read_csv("olist_customers_dataset.csv", dtype=str)
payments = pd.read_csv("olist_order_payments_dataset.csv", dtype=str)

items["price"] = pd.to_numeric(items.price, errors="coerce")
items["freight_value"] = pd.to_numeric(items.freight_value, errors="coerce")
items = items.groupby("order_id", as_index=False).agg(
    price=("price", "sum"), freight=("freight_value", "sum"), items=("order_item_id", "count"))
pay = payments.sort_values("payment_sequential").groupby("order_id", as_index=False).agg(
    payment_type=("payment_type", "first"))

df = orders.merge(items, on="order_id", how="left").merge(pay, on="order_id", how="left") \
           .merge(customers[["customer_id", "customer_state", "customer_city"]], on="customer_id", how="left")
df = df[pd.to_datetime(df.order_purchase_timestamp).dt.year == 2018]
```

One row per order. No customer identifier, name or address beyond the state and city is kept.

## What the extract contains

| Measure | Value |
| --- | --- |
| Orders | 54,011 |
| Order value (price + freight) | R$ 8,646,231.37 |
| Date range | 2018-01-01 to 2018-10-17 |
| Delivered | 52,783 |
| Still open at 2018-10-18 | 1,233 worth R$ 193,118.83 |

## The aging model, and what the source does not contain

Olist publishes order dates and delivery dates, but **no invoice due dates and no payment dates**.
So the model is stated rather than hidden:

| Term | Where it comes from |
| --- | --- |
| Invoice date | the order purchase timestamp in the data |
| Due date | invoice date + payment terms, 30 days by default and adjustable in the UI |
| Settlement | the delivery date: a marketplace order is only complete and collectable when it arrives |
| Open | not settled on or before the as-of date |
| Priority | amount x days overdue |

Nothing here invents an amount: every figure on screen is a real order value from the source.
