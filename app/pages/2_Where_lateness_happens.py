import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import pandas as pd
import streamlit as st
from src.config import PROJECT_ROOT

EXPORT_DIR = PROJECT_ROOT / "data_export"
MIN_ORDERS = 100


def check_exports():
    required = ["states.csv", "categories.csv"]
    missing = [f for f in required if not (EXPORT_DIR / f).exists()]
    if missing:
        st.error(f"Missing exported files: {', '.join(missing)}. "
                 "Run `python -m src.export_summaries` from the project root.")
        st.stop()


@st.cache_data
def load_states():
    return pd.read_csv(EXPORT_DIR / "states.csv")


@st.cache_data
def load_categories():
    return pd.read_csv(EXPORT_DIR / "categories.csv")


check_exports()

st.title("Where lateness happens")
st.caption("Precomputed from the historical data. Each order is counted once in every seller state "
           "or product category it involves, so these totals exceed the overall 96,470 orders.")

st.subheader("Seller states")
st.caption(f"States with fewer than {MIN_ORDERS} orders are excluded, because their rates are too unstable to compare.")
states = load_states()
st.bar_chart(states.set_index("seller_state")["late_rate_pct"])
st.dataframe(states, hide_index=True, use_container_width=True)

st.subheader("Product categories")
st.caption(f"Categories with fewer than {MIN_ORDERS} orders are excluded. Product category alone explains little: rates sit between about 4% and 9%.")
categories = load_categories()
st.bar_chart(categories.set_index("category")["late_rate_pct"])
st.dataframe(categories, hide_index=True, use_container_width=True)

st.info("Maranhão (MA) has the highest late rate among large seller states. The data cannot say why.")