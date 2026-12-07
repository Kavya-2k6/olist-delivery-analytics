import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import precision_score, recall_score
from src.config import PROJECT_ROOT
from src.compare_models import FEATURES
from src.final_test import REVIEW_SHARE

EXPORT_DIR = PROJECT_ROOT / "data_export"
MODEL_PATH = PROJECT_ROOT / "models" / "risk_model.joblib"

st.title("Risk ranking")
st.warning(
    "This is a weak triage aid, not an early-warning system. It ranks orders better than chance, "
    "but on the final test period its top 10% is only about 1.5 times as likely to be late. "
    "The scores are rankings, not probabilities, so do not read them as the chance an order is late."
)
st.caption("The scores below are computed live by the saved model on the held-out test orders "
           "(June to August 2018). The review table uses the frozen rule of reviewing the top 10%.")


@st.cache_resource
def load_model():
    if not MODEL_PATH.exists():
        st.error("Saved model not found in the models folder.")
        st.stop()
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_test_orders():
    path = EXPORT_DIR / "risk_test_orders.csv"
    if not path.exists():
        st.error("Missing risk_test_orders.csv. Run `python -m src.export_summaries`.")
        st.stop()
    return pd.read_csv(path)


def review_row(y, prob, share):
    base = y.mean()
    cutoff = np.quantile(prob, 1 - share)
    pred = (prob >= cutoff).astype(int)
    p = precision_score(y, pred, zero_division=0)
    return {
        "Orders reviewed": int(pred.sum()),
        "Late rate in reviewed": f"{p * 100:.1f}%",
        "Lift vs base": round(p / base, 2),
        "Share of late orders caught": f"{recall_score(y, pred, zero_division=0) * 100:.1f}%",
    }


test = load_test_orders()
model = load_model()

# Live inference: the saved model scores the test orders in the app
prob = model.predict_proba(test[FEATURES])[:, 1]
y = test["is_late"].values

st.subheader("Top of the ranking, reviewing 10% of test orders")
row = {"Period": "Final test (June to August 2018, untouched)",
       "Base late rate": f"{y.mean() * 100:.2f}%"}
row.update(review_row(y, prob, REVIEW_SHARE))
st.dataframe(pd.DataFrame([row]), hide_index=True, use_container_width=True)

st.subheader("What the model relies on")
st.caption("These are associations within the data, not causes. "
           "Each input is scaled, so the numbers can be compared with each other.")


@st.cache_data
def feature_weights():
    model_local = load_model()
    coefs = model_local.named_steps["model"].coef_[0]
    df = pd.DataFrame({"Input": FEATURES, "Weight": coefs})
    df["Direction"] = np.where(df["Weight"] > 0,
                               "Higher value goes with more late orders",
                               "Higher value goes with fewer late orders")
    df["Strength"] = df["Weight"].abs().round(3)
    return df.sort_values("Strength", ascending=False)[["Input", "Direction", "Strength"]]


st.dataframe(feature_weights(), hide_index=True, use_container_width=True)