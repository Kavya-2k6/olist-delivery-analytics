import numpy as np
import pandas as pd

SMOOTHING_K = 20


def add_seller_history_rate(df):
    """Adds 'seller_hist_rate' and 'seller_hist_n' to each order.

    Uses only outcomes of the same seller that were DELIVERED strictly before this
    order was PLACED. The rate is smoothed toward the overall rate of all outcomes
    known at that time. An order's own outcome is never used.
    """
    df = df.reset_index(drop=True).copy()
    purchase = pd.to_datetime(df["purchase_time"]).to_numpy()
    delivered = pd.to_datetime(df["delivered_date"]).to_numpy()
    sellers = df["seller_id"].to_numpy()
    late = df["is_late"].to_numpy().astype(float)

    by_known = np.argsort(delivered, kind="stable")
    by_placed = np.argsort(purchase, kind="stable")

    late_by_seller, n_by_seller = {}, {}
    total_late, total_n = 0.0, 0
    ptr = 0
    rate = np.zeros(len(df))
    counts = np.zeros(len(df), dtype=int)

    for i in by_placed:
        # Reveal outcomes delivered strictly before this order was placed
        while ptr < len(by_known) and delivered[by_known[ptr]] < purchase[i]:
            j = by_known[ptr]
            s = sellers[j]
            late_by_seller[s] = late_by_seller.get(s, 0.0) + late[j]
            n_by_seller[s] = n_by_seller.get(s, 0) + 1
            total_late += late[j]
            total_n += 1
            ptr += 1

        overall = total_late / total_n if total_n else 0.0
        s = sellers[i]
        n = n_by_seller.get(s, 0)
        l = late_by_seller.get(s, 0.0)
        rate[i] = (l + SMOOTHING_K * overall) / (n + SMOOTHING_K)
        counts[i] = n

    df["seller_hist_rate"] = rate
    df["seller_hist_n"] = counts
    return df