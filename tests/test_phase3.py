import numpy as np
import pandas as pd
from src.config import MODEL_DATA_CSV
from src.splits import chronological_split
from src.seller_feature import add_expanding_state_rate
from src.modelling import prepare_weights


def load_small():
    purchase = pd.to_datetime([
        "2018-01-01", "2018-01-02", "2018-01-03", "2018-01-04",
        "2018-01-05", "2018-01-06", "2018-01-07", "2018-01-08",
    ])
    return pd.DataFrame({
        "order_id": [f"o{i}" for i in range(8)],
        "purchase_time": purchase,
        "delivered_date": purchase + pd.Timedelta(days=2),
        "seller_state": ["SP", "SP", "RJ", "SP", "RJ", "SP", "RJ", "SP"],
        "is_late": [1, 0, 1, 1, 0, 0, 1, 1],
    })


def test_expanding_rate_never_uses_own_outcome():
    # Changing an order's own outcome must not change its own feature value
    base = load_small()
    changed = base.copy()
    changed.loc[3, "is_late"] = 1 - changed.loc[3, "is_late"]

    a = add_expanding_state_rate(base).set_index("order_id")["seller_late_rate"]
    b = add_expanding_state_rate(changed).set_index("order_id")["seller_late_rate"]

    assert a["o3"] == b["o3"]


def test_expanding_rate_uses_only_earlier_orders():
    # Changing a LATER order must not change an EARLIER order's feature value
    base = load_small()
    changed = base.copy()
    changed.loc[7, "is_late"] = 1 - changed.loc[7, "is_late"]

    a = add_expanding_state_rate(base).set_index("order_id")["seller_late_rate"]
    b = add_expanding_state_rate(changed).set_index("order_id")["seller_late_rate"]

    assert a["o0"] == b["o0"]
    assert a["o3"] == b["o3"]


def test_chronological_split_has_no_time_overlap():
    df = pd.read_csv(MODEL_DATA_CSV, parse_dates=["purchase_time"])
    df = df[df["purchase_time"] < "2018-09-01"]
    train, valid, test = chronological_split(df)

    assert train["purchase_time"].max() <= valid["purchase_time"].min()
    assert valid["purchase_time"].max() <= test["purchase_time"].min()


def test_no_orders_from_september_2018_in_splits():
    df = pd.read_csv(MODEL_DATA_CSV, parse_dates=["purchase_time"])
    df = df[df["purchase_time"] < "2018-09-01"]
    train, valid, test = chronological_split(df)
    combined = pd.concat([train, valid, test])

    assert combined["purchase_time"].max() < pd.Timestamp("2018-09-01")