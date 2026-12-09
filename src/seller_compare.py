import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score
from src.config import MODEL_DATA_CSV, MODEL_FEATURES
from src.splits import chronological_split
from src.modelling import prepare_weights, build_pipeline
from src.seller_feature import add_expanding_state_rate
from src.seller_history import add_seller_history_rate

CUTOFF_DATE = "2018-09-01"
REVIEW_SHARE = 0.10

VARIANTS = {
    "1. baseline (no state, no seller)": MODEL_FEATURES,
    "2. + state rate (current model)": MODEL_FEATURES + ["seller_late_rate"],
    "3. + state rate + seller history": MODEL_FEATURES + ["seller_late_rate", "seller_hist_rate"],
}


def prepared_splits():
    # Both history features look only backward in time, so they are built on the full
    # sorted table first, then split. Validation rows still see only earlier outcomes.
    df = pd.read_csv(MODEL_DATA_CSV, parse_dates=["purchase_time", "delivered_date"])
    df = df[df["purchase_time"] < CUTOFF_DATE]
    df = prepare_weights(df)
    df = add_expanding_state_rate(df)
    df = add_seller_history_rate(df)
    return chronological_split(df)


def evaluate(train, valid, features):
    pipe = build_pipeline("logistic")
    pipe.fit(train[features], train["is_late"])
    prob = pipe.predict_proba(valid[features])[:, 1]
    y = valid["is_late"].values

    cutoff = np.quantile(prob, 1 - REVIEW_SHARE)
    pred = (prob >= cutoff).astype(int)
    p = precision_score(y, pred, zero_division=0)
    return {
        "PR-AUC": round(average_precision_score(y, prob), 4),
        "ROC-AUC": round(roc_auc_score(y, prob), 4),
        "Top10 lift": round(p / y.mean(), 2),
        "Top10 recall %": round(recall_score(y, pred, zero_division=0) * 100, 1),
    }


if __name__ == "__main__":
    train, valid, _ = prepared_splits()
    print("Validation late rate:", round(valid["is_late"].mean() * 100, 2), "%")
    rows = {name: evaluate(train, valid, feats) for name, feats in VARIANTS.items()}
    print(pd.DataFrame(rows).T.to_string())