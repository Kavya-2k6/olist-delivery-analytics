from sklearn.metrics import average_precision_score, roc_auc_score
from src.config import MODEL_FEATURES
from src.compare_models import load_prepared, FEATURES
from src.modelling import build_pipeline

WITHOUT_STATE = MODEL_FEATURES
WITH_STATE = FEATURES


def score(features):
    train, valid, _ = load_prepared()
    pipe = build_pipeline("logistic")
    pipe.fit(train[features], train["is_late"])
    prob = pipe.predict_proba(valid[features])[:, 1]
    y = valid["is_late"]
    return round(average_precision_score(y, prob), 4), round(roc_auc_score(y, prob), 4)


if __name__ == "__main__":
    print("Without state feature  (PR-AUC, ROC-AUC):", score(WITHOUT_STATE))
    print("With state feature     (PR-AUC, ROC-AUC):", score(WITH_STATE))