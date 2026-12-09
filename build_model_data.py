import pandas as pd

# Load the tables we need
orders = pd.read_csv(
    "data/olist_orders_dataset.csv",
    parse_dates=[
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
)
items = pd.read_csv("data/olist_order_items_dataset.csv")
products = pd.read_csv("data/olist_products_dataset.csv")

# A product weight of 0 is impossible, so treat it as missing
products.loc[products["product_weight_g"] == 0, "product_weight_g"] = float("nan")

sellers = pd.read_csv("data/olist_sellers_dataset.csv")
customers = pd.read_csv("data/olist_customers_dataset.csv")

# Keep only delivered orders with a real delivery date
orders = orders[orders["order_status"] == "delivered"].copy()
orders = orders.dropna(subset=["order_delivered_customer_date"])

# Join: orders -> items -> products and sellers
df = orders.merge(items, on="order_id", how="inner")
df = df.merge(products, on="product_id", how="left")
df = df.merge(sellers, on="seller_id", how="left")
df = df.merge(customers, on="customer_id", how="left")

print("Rows after joining:", len(df))
print("Unique orders:", df["order_id"].nunique())
print("Columns:", list(df.columns))

# Features that are known at purchase time
# Calculate per-order totals from item rows
order_level = df.groupby("order_id").agg(
    customer_id=("customer_id", "first"),
    purchase_time=("order_purchase_timestamp", "first"),
    estimated_date=("order_estimated_delivery_date", "first"),
    delivered_date=("order_delivered_customer_date", "first"),
    n_items=("order_item_id", "count"),
    total_price=("price", "sum"),
    total_freight=("freight_value", "sum"),
    total_weight_g=("product_weight_g", lambda s: s.sum(min_count=1)),
    seller_state=("seller_state", "first"),
    customer_state=("customer_state", "first"),
).reset_index()

# Target: 1 if delivered after the estimated date, else 0
order_level["is_late"] = (
    order_level["delivered_date"] > order_level["estimated_date"]
).astype(int)

# Feature: promised delivery window in days (known at purchase time)
order_level["promised_days"] = (
    order_level["estimated_date"] - order_level["purchase_time"]
).dt.days

# Feature: same-state flag (1 if seller and customer share a state)
order_level["same_state"] = (
    order_level["seller_state"] == order_level["customer_state"]
).astype(int)

# Flag orders whose weight was missing, then fill with the median
order_level["weight_missing"] = order_level["total_weight_g"].isna().astype(int)
order_level["total_weight_g"] = order_level["total_weight_g"].fillna(
    order_level["total_weight_g"].median()
)
# Seller for each order: the seller of its lowest-numbered item.
# Chosen separately so no existing column changes.
first_seller = (
    df.sort_values("order_item_id")
      .groupby("order_id")["seller_id"]
      .first()
      .rename("seller_id")
)
order_level = order_level.merge(first_seller, left_on="order_id", right_index=True, how="left")

# Save the modelling table
order_level.to_csv("model_data.csv", index=False)

print("\nOne row per order:", len(order_level))
print("Late rate:", round(order_level["is_late"].mean() * 100, 2), "%")
print("Saved model_data.csv")