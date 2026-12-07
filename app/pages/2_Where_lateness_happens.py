import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import sqlite3
import pandas as pd
import streamlit as st
from src.config import DB_PATH

MIN_ORDERS = 100

STATE_SQL = """
WITH order_sellers AS (
    SELECT DISTINCT o.order_id, s.seller_state,
           CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
                THEN 1 ELSE 0 END AS is_late
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN sellers s ON s.seller_id = oi.seller_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT seller_state AS group_name,
       COUNT(*) AS delivered_orders,
       SUM(is_late) AS late_orders,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_rate_pct
FROM order_sellers
GROUP BY seller_state
HAVING COUNT(*) >= ?
ORDER BY late_rate_pct DESC
"""

CATEGORY_SQL = """
WITH order_categories AS (
    SELECT DISTINCT o.order_id,
           COALESCE(t.product_category_name_english, 'unknown') AS category,
           CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
                THEN 1 ELSE 0 END AS is_late
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN products p ON p.product_id = oi.product_id
    LEFT JOIN category_translation t
        ON t.product_category_name = p.product_category_name
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT category AS group_name,
       COUNT(*) AS delivered_orders,
       SUM(is_late) AS late_orders,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_rate_pct
FROM order_categories
GROUP BY category
HAVING COUNT(*) >= ?
ORDER BY late_rate_pct DESC
"""


@st.cache_data
def run_query(sql, min_orders):
    conn = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query(sql, conn, params=(min_orders,))
    finally:
        conn.close()


st.title("Where lateness happens")
st.caption("Each order is counted once in every seller state or product category it involves, "
           "so these totals exceed the overall 96,470 orders.")

st.subheader("Seller states")
st.caption(f"States with fewer than {MIN_ORDERS} orders are excluded, because their rates are too unstable to compare.")
states = run_query(STATE_SQL, MIN_ORDERS)
st.bar_chart(states.set_index("group_name")["late_rate_pct"])
st.dataframe(states, hide_index=True, use_container_width=True)

st.subheader("Product categories")
st.caption(f"Categories with fewer than {MIN_ORDERS} orders are excluded. Product category alone explains little: rates sit between about 4% and 9%.")
categories = run_query(CATEGORY_SQL, MIN_ORDERS)
st.bar_chart(categories.set_index("group_name")["late_rate_pct"])
st.dataframe(categories, hide_index=True, use_container_width=True)

st.info("Maranhão (MA) has the highest late rate among large seller states. The data cannot say why.")