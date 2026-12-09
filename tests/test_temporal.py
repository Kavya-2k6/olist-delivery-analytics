import pandas as pd
from src.seller_feature import add_expanding_state_rate


def orders(o0_late=1):
    # o0: placed 1 Jan, delivered 10 Jan
    # o1: placed 5 Jan, delivered 6 Jan
    # o2: placed 12 Jan, delivered 15 Jan
    return pd.DataFrame({
        "order_id": ["o0", "o1", "o2"],
        "purchase_time": pd.to_datetime(["2018-01-01", "2018-01-05", "2018-01-12"]),
        "delivered_date": pd.to_datetime(["2018-01-10", "2018-01-06", "2018-01-15"]),
        "seller_state": ["SP", "SP", "SP"],
        "is_late": [o0_late, 0, 1],
    })


def feat(df):
    return add_expanding_state_rate(df).set_index("order_id")["seller_late_rate"]


def test_undelivered_outcome_is_not_used():
    # o0 is delivered 10 Jan, after o1 is placed on 5 Jan, so o1 must see nothing
    assert feat(orders())["o1"] == 0.0


def test_delivered_outcomes_are_used_after_delivery():
    # o2 is placed 12 Jan. Known by then: o0 (late 1) and o1 (late 0). Rate = 0.5
    assert feat(orders())["o2"] == 0.5


def test_own_outcome_is_never_used():
    base = feat(orders())
    changed = orders()
    changed.loc[2, "is_late"] = 0
    assert feat(changed)["o2"] == base["o2"]


def test_later_outcome_does_not_change_earlier_order():
    # Flipping o0's outcome must not change o1, which was placed before o0 was delivered
    assert feat(orders(o0_late=0))["o1"] == feat(orders(o0_late=1))["o1"]


def test_known_outcome_does_change_later_order():
    # Once o0 is delivered, its outcome must affect o2
    assert feat(orders(o0_late=0))["o2"] != feat(orders(o0_late=1))["o2"]