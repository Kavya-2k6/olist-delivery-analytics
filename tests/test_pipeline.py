import sqlite3
import pandas as pd
from src.config import DB_PATH, MODEL_DATA_CSV, MODEL_FEATURES

SQL_FILE = "sql/analysis.sql"


def get_conn():
    return sqlite3.connect(DB_PATH)


def test_row_counts():
    conn = get_conn()
    try:
        assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 99441
        assert conn.execute("SELECT COUNT(*) FROM order_items").fetchone()[0] == 112650
    finally:
        conn.close()


def test_order_ids_unique():
    conn = get_conn()
    try:
        dupes = conn.execute(
            "SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM orders"
        ).fetchone()[0]
        assert dupes == 0
    finally:
        conn.close()


def test_q1_known_values():
    # Q1 is the first statement in the SQL file
    q1 = open(SQL_FILE).read().split(";")[0]
    conn = get_conn()
    try:
        result = conn.execute(q1).fetchone()
    finally:
        conn.close()
    assert result == (96470, 7826, 8.11)


def test_q2_minimum_volume():
    # Q2 is the second statement. Every state in it must have at least 100 orders.
    q2 = open(SQL_FILE).read().split(";")[1]
    conn = get_conn()
    try:
        rows = conn.execute(q2).fetchall()
    finally:
        conn.close()
    assert len(rows) > 0
    assert all(row[1] >= 100 for row in rows)


def test_model_data_shape_and_values():
    df = pd.read_csv(MODEL_DATA_CSV)
    assert len(df) == 96470
    assert df["order_id"].is_unique
    assert df.isna().sum().sum() == 0
    assert (df["total_weight_g"] > 0).all()
    assert set(df["is_late"].unique()) <= {0, 1}
    assert round(df["is_late"].mean() * 100, 2) == 8.11


def test_no_leakage_in_features():
    forbidden = {"is_late", "delivered_date", "purchase_time", "estimated_date"}
    assert not forbidden.intersection(MODEL_FEATURES)