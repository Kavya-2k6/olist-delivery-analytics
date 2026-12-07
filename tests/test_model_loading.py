import joblib
import numpy as np
import pandas as pd
from src.config import MODEL_DATA_CSV, MODEL_FEATURES
from src.save_model import MODEL_PATH
from src.compare_models import FEATURES


def test_feature_list_matches_model_inputs():
    # The app must send inputs in the same order and set the model was trained on
    assert FEATURES == MODEL_FEATURES + ["seller_late_rate"]


def test_saved_model_exists():
    assert MODEL_PATH.exists(), "Run python -m src.save_model first"


def test_saved_model_predicts_probabilities():
    model = joblib.load(MODEL_PATH)
    df = pd.read_csv(MODEL_DATA_CSV, parse_dates=["purchase_time"]).head(50)
    df = df.assign(seller_late_rate=0.08)
    prob = model.predict_proba(df[FEATURES])[:, 1]

    assert len(prob) == 50
    assert np.all((prob >= 0) & (prob <= 1))


def test_saved_model_rejects_missing_feature():
    # A wrong or missing input must fail loudly, not give a silent guess
    model = joblib.load(MODEL_PATH)
    df = pd.read_csv(MODEL_DATA_CSV).head(5)
    try:
        model.predict_proba(df[MODEL_FEATURES])
        raised = False
    except Exception:
        raised = True
    assert raised