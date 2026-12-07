import pandas as pd


def add_seller_late_rate(train, other):
    # Calculate each state's late rate from training orders only
    rates = train.groupby("seller_state")["is_late"].mean()
    overall = train["is_late"].mean()

    train = train.copy()
    other = other.copy()

    # Map each order to its state's training late rate.
    # States not seen in training get the overall training rate.
    train["seller_late_rate"] = train["seller_state"].map(rates).fillna(overall)
    other["seller_late_rate"] = other["seller_state"].map(rates).fillna(overall)
    return train, other