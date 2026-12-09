import numpy as np
import pandas as pd

MIN_HISTORY = 50


def add_expanding_state_rate(df):
    """Adds 'seller_late_rate' to each order, using only outcomes known at purchase time.

    An earlier order's outcome counts only if it was DELIVERED strictly before this
    order was PLACED. The order's own outcome is never used. If a state has fewer than
    MIN_HISTORY known outcomes, the overall rate of known outcomes is used instead.
    """
    df = df.reset_index(drop=True).copy()
    purchase = pd.to_datetime(df["purchase_time"]).to_numpy()
    delivered = pd.to_datetime(df["delivered_date"]).to_numpy()
    states = df["seller_state"].to_numpy()
    late = df["is_late"].to_numpy().astype(float)

    by_known = np.argsort(delivered, kind="stable")   # outcomes, in the order they become known
    by_placed = np.argsort(purchase, kind="stable")   # orders, in the order they are placed

    late_by_state, count_by_state = {}, {}
    total_late, total_count = 0.0, 0
    ptr = 0
    rate = np.zeros(len(df))

    for i in by_placed:
        # Reveal every outcome delivered strictly before this order was placed
        while ptr < len(by_known) and delivered[by_known[ptr]] < purchase[i]:
            j = by_known[ptr]
            s = states[j]
            late_by_state[s] = late_by_state.get(s, 0.0) + late[j]
            count_by_state[s] = count_by_state.get(s, 0) + 1
            total_late += late[j]
            total_count += 1
            ptr += 1

        overall = total_late / total_count if total_count else 0.0
        n_state = count_by_state.get(states[i], 0)
        if n_state >= MIN_HISTORY:
            rate[i] = late_by_state[states[i]] / n_state
        else:
            rate[i] = overall

    df["seller_late_rate"] = rate
    return df