import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import pandas as pd
import streamlit as st
from src.compare_models import load_prepared, FEATURES
from src.modelling import build_pipeline
from src.final_test import MODEL, REVIEW_SHARE

st.title("Risk ranking")
st.warning(
    "This is a weak triage aid, not an early-warning system. It ranks orders better than "
    "chance, but on the final test period its top 10% is only about 1.5 times as likely to be late. "
    "Do not use it to decide on individual orders."
)


@st.cache_data
def fit_and_score():
    # Same frozen decisions as the pipeline: train on earlier periods, score validation and test
    train, valid, test = load_prepared()
    pipe = build_pipeline(MODEL)
    pipe.fit(train[FEATURES], train["is_late"])
    valid_prob = pipe.predict_proba(valid[FEATURES])[:, 1]

    fit_data = pd.concat([train, valid])
    final = build_pipeline(MODEL)
    final.fit(fit_data[FEATURES], fit_data["is_late"])
    test_prob = final.predict_proba(test[FEATURES])[:, 1]

    return (valid["is_late"].values, valid_prob,
            test["is_late"].values, test_prob)


def review_row(y, prob, share):
    import numpy as np
    from sklearn.metrics import precision_score, recall_score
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


y_v, p_v, y_t, p_t = fit_and_score()

st.subheader("Top of the ranking, reviewing 10% of orders")
st.caption("Validation is the period used to choose the model. Test is the untouched final period.")

rows = []
for label, y, p in [("Validation (mid-Apr to late Jun 2018)", y_v, p_v), ("Final test (late Jun to Aug 2018)", y_t, p_t)]:
    base_txt = f"{y.mean() * 100:.2f}%"
    row = {"Period": label, "Base late rate": base_txt}
    row.update(review_row(y, p, REVIEW_SHARE))
    rows.append(row)

st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

st.subheader("Reading the numbers")
st.write(
    "Lift is how many times more likely a reviewed order is to be late than a random order. "
    "On validation the top 10% reached about 3.2 times the base rate. On the final test it dropped to about 1.5. "
    "The drop is reported, not hidden. Its cause is not established."
)