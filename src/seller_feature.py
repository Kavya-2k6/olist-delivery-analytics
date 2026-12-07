import numpy as np
import pandas as pd

MIN_HISTORY = 50


def add_expanding_state_rate(df):
    # Adds 'seller_late_rate' to each order, using only orders placed earlier.
    df = df.sort_values("purchase_time").copy()
    late = df["is_late"].astype(float)

    # Fallback: late rate across ALL earlier orders
    earlier_all = np.arange(len(df))
    late_before_all = (late.cumsum() - late).values
    overall = np.where(earlier_all > 0,
                       late_before_all / np.maximum(earlier_all, 1),
                       0.0)

    # Per state: how many earlier orders, and how many of them were late
    earlier_state = df.groupby("seller_state").cumcount().values
    late_before_state = (late.groupby(df["seller_state"]).cumsum() - late).values
    state_rate = np.where(earlier_state > 0,
                          late_before_state / np.maximum(earlier_state, 1),
                          0.0)

    # Use the state's own rate once it has enough history, otherwise the fallback
    df["seller_late_rate"] = np.where(earlier_state >= MIN_HISTORY,
                                      state_rate, overall)
    return df.sort_index()