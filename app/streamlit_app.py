import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import sqlite3
import pandas as pd
import streamlit as st
from src.config import DB_PATH

st.set_page_config(page_title="Olist Delivery Analytics", layout="wide")


def check_database():
    if not Path(DB_PATH).exists():
        st.error(
            "The database `olist.db` was not found. "
            "Run `python run_pipeline.py` from the project root to build it."
        )
        st.stop()


@st.cache_data
def monthly_trend():
    conn = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query("""
            SELECT substr(order_purchase_timestamp, 1, 7) AS month,
                   COUNT(*) AS delivered_orders,
                   ROUND(100.0 * SUM(CASE WHEN order_delivered_customer_date >
                         order_estimated_delivery_date THEN 1 ELSE 0 END)
                         / COUNT(*), 2) AS late_rate_pct
            FROM orders
            WHERE order_status = 'delivered'
              AND order_delivered_customer_date IS NOT NULL
            GROUP BY month
            HAVING COUNT(*) >= 100
            ORDER BY month
        """, conn)
    finally:
        conn.close()


@st.cache_data
def overall_rate():
    conn = sqlite3.connect(DB_PATH)
    try:
        return conn.execute("""
            SELECT COUNT(*),
                   SUM(CASE WHEN order_delivered_customer_date >
                       order_estimated_delivery_date THEN 1 ELSE 0 END),
                   ROUND(100.0 * SUM(CASE WHEN order_delivered_customer_date >
                       order_estimated_delivery_date THEN 1 ELSE 0 END) / COUNT(*), 2)
            FROM orders
            WHERE order_status = 'delivered'
              AND order_delivered_customer_date IS NOT NULL
        """).fetchone()
    finally:
        conn.close()


check_database()

st.title("Olist Delivery Analytics")
st.caption("Late deliveries on the Olist marketplace, 2016 to 2018")

delivered, late, rate = overall_rate()
col1, col2, col3 = st.columns(3)
col1.metric("Delivered orders", f"{delivered:,}")
col2.metric("Late orders", f"{late:,}")
col3.metric("Late rate", f"{rate}%")

st.subheader("Late rate by purchase month")
st.caption("Months with fewer than 100 delivered orders are excluded. "
           "The earliest month (2016-10, 265 orders) and the latest months may be "
           "incomplete or unrepresentative, so read them with care.")
trend = monthly_trend()
st.line_chart(trend.set_index("month")["late_rate_pct"])

st.info("Late rate spikes in November 2017 and February to March 2018. "
        "The data does not show why.")