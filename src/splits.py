import pandas as pd

TRAIN_FRACTION = 0.70
VALID_FRACTION = 0.15  # the rest (0.15) is test


def chronological_split(df, time_col="purchase_time"):
    # Sort by time so the earliest orders come first
    df = df.sort_values(time_col).reset_index(drop=True)

    n = len(df)
    train_end = int(n * TRAIN_FRACTION)
    valid_end = int(n * (TRAIN_FRACTION + VALID_FRACTION))

    train = df.iloc[:train_end]
    valid = df.iloc[train_end:valid_end]
    test = df.iloc[valid_end:]
    return train, valid, test