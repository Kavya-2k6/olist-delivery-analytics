import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import precision_score, recall_score
from src.compare_models import load_prepared, FEATURES
from src.final_test import REVIEW_SHARE
from src.save_model import MODEL_PATH

st.title("Risk ranking")
st.warning(
    "This is a weak triage aid, not an early-warning system. It ranks orders better than "
    "chance, but on the final test period its top 10% is only about 1.5 times as likely to be late. "
    "Do not use it to decide on individual orders."
)


@st.cache_resource
def load_saved_model():
    if not MODEL_PATH.exists():
        st.error("Saved model not found. Run `python -m src.save_model` first.")
        st.stop()
    return joblib.load(MODEL_PATH)


@st.cache_data
def score_periods():
    # Scores validation and test with the saved model, so the page matches the pipeline
    train, valid, test = load_prepared()
    model = load_saved_model()
    valid_prob = model.predict_proba(valid[FEATURES])[:, 1]
    test_prob = model.predict_proba(test[FEATURES])[:, 1]
    return (valid["is_late"].values, valid_prob,
            test["is_late"].values, test_prob)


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


y_v, p_v, y_t, p_t = score_periods()

st.subheader("Top of the ranking, reviewing 10% of orders")
st.caption("Validation was used to build the saved model, so it is shown for reference only. "
           "The final test is the honest result.")

rows = []
for label, y, p in [
    ("Validation (already used for training, reference only)", y_v, p_v),
    ("Final test (late Jun to Aug 2018, untouched)", y_t, p_t),
]:
    row = {"Period": label, "Base late rate": f"{y.mean() * 100:.2f}%"}
    row.update(review_row(y, p, REVIEW_SHARE))
    rows.append(row)

st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

st.subheader("Reading the numbers")
st.write(
    "Lift is how many times more likely a reviewed order is to be late than a random order. "
    "The final test row is the honest result. It dropped to about 1.5, from about 3.2 on validation "
    "when the model was being chosen. The cause of the drop is not established."
)
st.subheader("What the model relies on")
st.caption("These are associations within the data, not causes. "
           "Each input is scaled, so the numbers can be compared with each other.")


@st.cache_data
def feature_weights():
    model = load_saved_model()
    coefs = model.named_steps["model"].coef_[0]
    names = FEATURES
    df = pd.DataFrame({"Input": names, "Weight": coefs})
    df["Direction"] = np.where(df["Weight"] > 0,
                               "Higher value goes with more late orders",
                               "Higher value goes with fewer late orders")
    df["Strength"] = df["Weight"].abs().round(3)
    return df.sort_values("Strength", ascending=False)[["Input", "Direction", "Strength"]]


st.dataframe(feature_weights(), hide_index=True, use_container_width=True)