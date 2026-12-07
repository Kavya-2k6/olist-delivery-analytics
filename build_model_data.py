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