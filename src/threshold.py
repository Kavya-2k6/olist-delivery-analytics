import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score
from src.compare_models import load_prepared, FEATURES
from src.modelling import build_pipeline

REVIEW_SHARES = [0.01, 0.05, 0.10, 0.20, 0.30]


def review_table():
    train, valid, _ = load_prepared()
    pipe = build_pipeline("logistic")
    pipe.fit(train[FEATURES], train["is_late"])
    prob = pipe.predict_proba(valid[FEATURES])[:, 1]
    y = valid["is_late"].values
    base = y.mean()

    rows = []
    for share in REVIEW_SHARES:
        # The score that separates the top `share` of orders from the rest
        cutoff = np.quantile(prob, 1 - share)
        pred = (prob >= cutoff).astype(int)
        p = precision_score(y, pred, zero_division=0)
        r = recall_score(y, pred, zero_division=0)
        rows.append({
            "reviewed_share_pct": round(share * 100, 1),
            "orders_flagged": int(pred.sum()),
            "precision_pct": round(p * 100, 1),
            "recall_pct": round(r * 100, 1),
            "lift_vs_base": round(p / base, 2),
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    _, valid, _ = load_prepared()
    print("Base late rate:", round(valid["is_late"].mean() * 100, 2), "%")
    print(review_table().to_string(index=False))