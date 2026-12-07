from pathlib import Path

# The project root is the folder above src/
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
ORDERS_CSV = DATA_DIR / "olist_orders_dataset.csv"
ITEMS_CSV = DATA_DIR / "olist_order_items_dataset.csv"
PRODUCTS_CSV = DATA_DIR / "olist_products_dataset.csv"
SELLERS_CSV = DATA_DIR / "olist_sellers_dataset.csv"
CUSTOMERS_CSV = DATA_DIR / "olist_customers_dataset.csv"

MODEL_DATA_CSV = PROJECT_ROOT / "model_data.csv"
DB_PATH = PROJECT_ROOT / "olist.db"