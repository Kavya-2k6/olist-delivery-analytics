import pandas as pd

# Load only the columns we need
orders = pd.read_csv(
    "data/olist_orders_dataset.csv",
    parse_dates=[
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
)

# 1. How many orders are there, and what statuses do they have?
print("Total orders:", len(orders))
print("\nOrder status counts:")
print(orders["order_status"].value_counts())

# 2. Keep only delivered orders with a real delivery date
delivered = orders[orders["order_status"] == "delivered"].copy()
print("\nDelivered orders:", len(delivered))
print("Delivered orders missing a delivery date:",
      delivered["order_delivered_customer_date"].isna().sum())

# 3. Define late: actual delivery date is after the estimated date
delivered = delivered.dropna(subset=["order_delivered_customer_date"])
delivered["is_late"] = (
    delivered["order_delivered_customer_date"]
    > delivered["order_estimated_delivery_date"]
)

late_count = delivered["is_late"].sum()
print("\nLate deliveries:", late_count)
print("Late rate:", round(late_count / len(delivered) * 100, 2), "%")