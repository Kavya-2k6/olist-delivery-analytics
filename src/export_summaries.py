import sqlite3
from pathlib import Path
import pandas as pd
from src.config import DB_PATH, PROJECT_ROOT
from src.compare_models import load_prepared, FEATURES
from src.save_model import MODEL_PATH

EXPORT_DIR = PROJECT_ROOT / "data_export"


def run_query(sql):
    conn = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query(sql, conn)
    finally:
        conn.close()


def export_sql_tables():
    conn = sqlite3.connect(DB_PATH)
    try:
        statements = [s.strip() for s in open(PROJECT_ROOT / "sql" / "analysis.sql").read().split(";") if s.strip()]
        clean = ["\n".join(l for l in s.splitlines() if not l.strip().startswith("--")) for s in statements]
        pd.read_sql_query(clean[1], conn).to_csv(EXPORT_DIR / "states.csv", index=False)
        pd.read_sql_query(clean[3], conn).to_csv(EXPORT_DIR / "categories.csv", index=False)
        pd.read_sql_query(clean[2], conn).to_csv(EXPORT_DIR / "monthly.csv", index=False)
        pd.read_sql_query(clean[0], conn).to_csv(EXPORT_DIR / "overall.csv", index=False)
    finally:
        conn.close()
    return 4


def export_risk_test():
    import joblib
    _, _, test = load_prepared()
    model = joblib.load(MODEL_PATH)
    out = test[["order_id", "purchase_time", "is_late"] + FEATURES].copy()
    out["risk_score"] = model.predict_proba(test[FEATURES])[:, 1]
    out.to_csv(EXPORT_DIR / "risk_test_orders.csv", index=False)
    return len(out)


if __name__ == "__main__":
    EXPORT_DIR.mkdir(exist_ok=True)
    print("SQL tables exported:", export_sql_tables())
    print("Risk test orders exported:", export_risk_test())