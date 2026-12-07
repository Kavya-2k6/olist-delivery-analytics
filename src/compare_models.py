import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score
from src.config import MODEL_DATA_CSV, MODEL_FEATURES
from src.splits import chronological_split
from src.modelling import prepare_weights, build_pipeline
from src.seller_feature import add_expanding_state_rate

FEATURES = MODEL_FEATURES + ["seller_late_rate"]
CUTOFF_DATE = "2018-09-01"


def load_prepared():
    # One place for all preparation, so every script uses identical data
    df = pd.read_csv(MODEL_DATA_CSV, parse_dates=["purchase_time"])
    df = df[df["purchase_time"] < CUTOFF_DATE]
    df = prepare_weights(df)
    df = add_expanding_state_rate(df)
    return chronological_split(df)


def compare(model_names=("logistic", "forest")):
    train, valid, _ = load_prepared()
    results = {}
    for name in model_names:
        pipe = build_pipeline(name)
        pipe.fit(train[FEATURES], train["is_late"])
        prob = pipe.predict_proba(valid[FEATURES])[:, 1]
        pred = (prob >= 0.5).astype(int)
        y = valid["is_late"]
        results[name] = {
            "PR-AUC": round(average_precision_score(y, prob), 4),
            "ROC-AUC": round(roc_auc_score(y, prob), 4),
            "Precision": round(precision_score(y, pred, zero_division=0), 4),
            "Recall": round(recall_score(y, pred, zero_division=0), 4),
        }
    return pd.DataFrame(results).T


if __name__ == "__main__":
    _, valid, _ = load_prepared()
    print("Validation late rate:", round(valid["is_late"].mean() * 100, 2), "%")
    print(compare())