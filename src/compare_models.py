import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score
from src.config import MODEL_DATA_CSV, MODEL_FEATURES
from src.splits import chronological_split
from src.modelling import prepare_weights, build_pipeline


def compare(model_names=("logistic", "forest")):
    df = pd.read_csv(MODEL_DATA_CSV, parse_dates=["purchase_time"])
    df = prepare_weights(df)
    train, valid, _ = chronological_split(df)

    results = {}
    for name in model_names:
        pipe = build_pipeline(name)
        pipe.fit(train[MODEL_FEATURES], train["is_late"])

        # Probability that each validation order is late
        prob = pipe.predict_proba(valid[MODEL_FEATURES])[:, 1]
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
    print("Validation late rate:", round(
        chronological_split(prepare_weights(
            pd.read_csv(MODEL_DATA_CSV, parse_dates=["purchase_time"])))[1]["is_late"].mean() * 100, 2), "%")
    print(compare())