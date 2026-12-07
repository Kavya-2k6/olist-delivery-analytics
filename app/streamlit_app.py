import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st
from src.config import PROJECT_ROOT

EXPORT_DIR = PROJECT_ROOT / "data_export"

st.set_page_config(page_title="Olist Delivery Analytics", layout="wide")


def check_exports():
    required = ["overall.csv", "monthly.csv"]
    missing = [f for f in required if not (EXPORT_DIR / f).exists()]
    if missing:
        st.error(f"Missing exported files: {', '.join(missing)}. "
                 "Run `python -m src.export_summaries` from the project root.")
        st.stop()


@st.cache_data
def overall():
    return pd.read_csv(EXPORT_DIR / "overall.csv").iloc[0]


@st.cache_data
def monthly():
    return pd.read_csv(EXPORT_DIR / "monthly.csv")


check_exports()

st.title("Olist Delivery Analytics")
st.caption("Late deliveries on the Olist marketplace, 2016 to 2018. "
           "All figures on this page are precomputed from the historical data.")

row = overall()
col1, col2, col3 = st.columns(3)
col1.metric("Delivered orders", f"{int(row['delivered_orders']):,}")
col2.metric("Late orders", f"{int(row['late_orders']):,}")
col3.metric("Late rate", f"{row['late_rate_pct']}%")

st.subheader("Late rate by purchase month")
st.caption("Months with fewer than 100 delivered orders are excluded. "
           "The earliest month (2016-10, 265 orders) and the latest months may be "
           "incomplete or unrepresentative, so read them with care.")
trend = monthly()
st.line_chart(trend.set_index("purchase_month")["late_rate_pct"])

st.info("Late rate spikes in November 2017 and February to March 2018. "
        "The data does not show why.")