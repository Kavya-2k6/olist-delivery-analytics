import sqlite3
import pandas as pd
from src.config import (
    DB_PATH, ORDERS_CSV, ITEMS_CSV, PRODUCTS_CSV,
    SELLERS_CSV, CUSTOMERS_CSV, CATEGORY_CSV,
)

# Each entry: table name -> CSV file
TABLES = {
    "orders": ORDERS_CSV,
    "order_items": ITEMS_CSV,
    "products": PRODUCTS_CSV,
    "sellers": SELLERS_CSV,
    "customers": CUSTOMERS_CSV,
    "category_translation": CATEGORY_CSV,
}

def build_database():
    # sqlite3.connect creates the file if it doesn't exist
    conn = sqlite3.connect(DB_PATH)
    try:
        for table_name, csv_path in TABLES.items():
            df = pd.read_csv(csv_path)
            # if_exists="replace" rebuilds the table, so reruns don't duplicate rows
            df.to_sql(table_name, conn, if_exists="replace", index=False)
            print(f"{table_name}: {len(df)} rows loaded")
    finally:
        # Always close the connection, even if an error happens
        conn.close()
    print(f"\nDatabase saved to {DB_PATH}")

if __name__ == "__main__":
    build_database()