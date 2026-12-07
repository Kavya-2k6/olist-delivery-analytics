from pathlib import Path

# The project root is the folder above src/
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
ORDERS_CSV = DATA_DIR / "olist_orders_dataset.csv"
ITEMS_CSV = DATA_DIR / "olist_order_items_dataset.csv"
PRODUCTS_CSV = DATA_DIR / "olist_products_dataset.csv"
SELLERS_CSV = DATA_DIR / "olist_sellers_dataset.csv"
CUSTOMERS_CSV = DATA_DIR / "olist_customers_dataset.csv"
CATEGORY_CSV = DATA_DIR / "product_category_name_translation.csv"
MODEL_DATA_CSV = PROJECT_ROOT / "model_data.csv"
DB_PATH = PROJECT_ROOT / "olist.db"
# Features the model is allowed to use. Each is known at purchase time.
MODEL_FEATURES = [
    "n_items",
    "total_price",
    "total_freight",
    "total_weight_g",
    "promised_days",
    "same_state",
]