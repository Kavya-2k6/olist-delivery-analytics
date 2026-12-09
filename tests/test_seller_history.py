import pandas as pd
from src.seller_history import add_seller_history_rate


def orders(o0_late=1, o2_late=1):
    # o0 (seller A): placed 1 Jan, delivered 10 Jan
    # o1 (seller A): placed 5 Jan, delivered 6 Jan
    # o2 (seller A): placed 12 Jan, delivered 15 Jan
    # o3 (seller B): placed 13 Jan, delivered 14 Jan
    return pd.DataFrame({
        "order_id": ["o0", "o1", "o2", "o3"],
        "purchase_time": pd.to_datetime(["2018-01-01", "2018-01-05", "2018-01-12", "2018-01-13"]),
        "delivered_date": pd.to_datetime(["2018-01-10", "2018-01-06", "2018-01-15", "2018-01-14"]),
        "seller_id": ["A", "A", "A", "B"],
        "is_late": [o0_late, 0, o2_late, 0],
    })


def feat(df, col="seller_hist_rate"):
    return add_seller_history_rate(df).set_index("order_id")[col]


def test_own_outcome_is_never_used():
    base = feat(orders())["o2"]
    changed = feat(orders(o2_late=0))["o2"]
    assert base == changed

def test_undelivered_outcome_is_not_used():
    # o0 is delivered 10 Jan, after o1 is placed on 5 Jan, so o1 must see no history
    assert feat(orders(), "seller_hist_n")["o1"] == 0
    assert feat(orders(o0_late=0))["o1"] == feat(orders(o0_late=1))["o1"]


def test_delivered_outcome_changes_later_order():
    # o2 is placed 12 Jan, after o0 was delivered, so o0's outcome must affect o2
    assert feat(orders(o0_late=0))["o2"] != feat(orders(o0_late=1))["o2"]


def test_unknown_seller_uses_overall_rate():
    # o3 (seller B) has no history, so its rate is the overall rate of known outcomes
    df = add_seller_history_rate(orders()).set_index("order_id")
    assert df.loc["o3", "seller_hist_n"] == 0
    assert df.loc["o3", "seller_hist_rate"] == 0.5