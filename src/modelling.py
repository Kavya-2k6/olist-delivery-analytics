import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier


def prepare_weights(df):
    # Put back the blanks that were filled earlier with the full-dataset median,
    # so the Pipeline can fill them using training data only.
    df = df.copy()
    df.loc[df["weight_missing"] == 1, "total_weight_g"] = np.nan
    return df


def build_pipeline(model_name="logistic"):
    if model_name == "logistic":
        model = LogisticRegression(max_iter=1000, class_weight="balanced")
    elif model_name == "forest":
        model = RandomForestClassifier(
            n_estimators=200,
            min_samples_leaf=20,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        )
    else:
        raise ValueError(f"Unknown model: {model_name}")

    return Pipeline([
        ("impute", SimpleImputer(strategy="median")),  # learns median from training only
        ("scale", StandardScaler()),                    # learns mean and spread from training only
        ("model", model),
    ])