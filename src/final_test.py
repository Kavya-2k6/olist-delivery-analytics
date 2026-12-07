import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score
from src.compare_models import load_prepared, FEATURES
from src.modelling import build_pipeline

# Frozen decisions. Do not change after seeing test results.
MODEL = "logistic"
REVIEW_SHARE = 0.10


def final_test():
    train, valid, test = load_prepared()

    # Train on train + validation, so the test period is the only unseen data
    fit_data = pd.concat([train, valid])
    pipe = build_pipeline(MODEL)
    pipe.fit(fit_data[FEATURES], fit_data["is_late"])

    prob = pipe.predict_proba(test[FEATURES])[:, 1]
    y = test["is_late"].values
    base = y.mean()

    cutoff = pd.Series(prob).quantile(1 - REVIEW_SHARE)
    pred = (prob >= cutoff).astype(int)

    return {
        "test_orders": len(test),
        "test_late_rate_pct": round(base * 100, 2),
        "PR-AUC": round(average_precision_score(y, prob), 4),
        "ROC-AUC": round(roc_auc_score(y, prob), 4),
        "top10pct_orders": int(pred.sum()),
        "top10pct_precision_pct": round(precision_score(y, pred, zero_division=0) * 100, 1),
        "top10pct_recall_pct": round(recall_score(y, pred, zero_division=0) * 100, 1),
        "top10pct_lift": round(precision_score(y, pred, zero_division=0) / base, 2),
    }


if __name__ == "__main__":
    for key, value in final_test().items():
        print(f"{key}: {value}")