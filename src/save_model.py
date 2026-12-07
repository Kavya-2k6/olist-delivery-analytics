import joblib
import pandas as pd
from src.config import PROJECT_ROOT
from src.compare_models import load_prepared, FEATURES
from src.modelling import build_pipeline
from src.final_test import MODEL

MODEL_PATH = PROJECT_ROOT / "models" / "risk_model.joblib"


def save_model():
    # Same frozen decision as the final test: train on train + validation
    train, valid, _ = load_prepared()
    fit_data = pd.concat([train, valid])

    pipe = build_pipeline(MODEL)
    pipe.fit(fit_data[FEATURES], fit_data["is_late"])

    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(pipe, MODEL_PATH)
    return MODEL_PATH


if __name__ == "__main__":
    print("Saved model to", save_model())