import sqlite3
import pandas as pd
from src.config import DB_PATH, MODEL_DATA_CSV, MODEL_FEATURES

SQL_FILE = "sql/analysis.sql"


def get_conn():
    return sqlite3.connect(DB_PATH)


def get_statement(index):
    # Splits the SQL file into statements and returns the one at this index
    with open(SQL_FILE) as f:
        statements = [s.strip() for s in f.read().split(";") if s.strip()]
    # Remove comment-only lines so each statement runs cleanly
    cleaned = []
    for s in statements:
        lines = [l for l in s.splitlines() if not l.strip().startswith("--")]
        cleaned.append("\n".join(lines))
    return cleaned[index]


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
    conn = get_conn()
    try:
        result = conn.execute(get_statement(0)).fetchone()
    finally:
        conn.close()
    assert result == (96470, 7826, 8.11)


def test_q2_minimum_volume():
    conn = get_conn()
    try:
        rows = conn.execute(get_statement(1)).fetchall()
    finally:
        conn.close()
    assert len(rows) > 0
    assert all(row[1] >= 100 for row in rows)


def test_q3_months_have_minimum_volume():
    conn = get_conn()
    try:
        rows = conn.execute(get_statement(2)).fetchall()
    finally:
        conn.close()
    assert len(rows) > 0
    assert all(row[1] >= 100 for row in rows)
    # Every month should have a valid late rate between 0 and 100
    assert all(0 <= row[3] <= 100 for row in rows)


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


def test_q5_days_late_is_positive():
    conn = get_conn()
    try:
        avg_all, avg_late, count = conn.execute(get_statement(4)).fetchone()
    finally:
        conn.close()
    assert count == 96470
    assert avg_late > 0

def test_q6_sellers_have_minimum_volume():
    conn = get_conn()
    try:
        rows = conn.execute(get_statement(5)).fetchall()
    finally:
        conn.close()
    assert len(rows) > 0
    assert all(row[1] >= 50 for row in rows)

def test_q7_rates_are_valid():
    conn = get_conn()
    try:
        rows = conn.execute(get_statement(6)).fetchall()
    finally:
        conn.close()
    assert len(rows) > 0
    assert all(row[1] >= 50 for row in rows)
    assert all(0 <= row[3] <= 100 for row in rows)

def test_q8_concentration_is_a_valid_share():
    conn = get_conn()
    try:
        n_sellers, late_top, total, share = conn.execute(get_statement(7)).fetchone()
    finally:
        conn.close()
    assert n_sellers > 0
    assert 0 < share <= 100
    assert late_top <= total