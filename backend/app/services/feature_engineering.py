import pandas as pd

FEATURE_COLUMNS = [
    "amount",
    "hour_of_day",
    "is_off_hours",
    "is_high_amount",
    "rounded_amount_flag",
    "customer_avg_amount",
    "customer_txn_count",
    "amount_deviation_from_customer_avg",
    "merchant_txn_count",
    "is_new_merchant",
    "customer_category_count",
    "is_unusual_category",
    "is_location_mismatch",
]

def build_behavior_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    customer_avg = df.groupby("customer_id")["amount"].transform("mean")
    customer_count = df.groupby("customer_id")["transaction_id"].transform("count")
    merchant_count = df.groupby("merchant")["transaction_id"].transform("count")

    category_count = (
        df.groupby(["customer_id", "category"])["transaction_id"]
        .transform("count")
    )

    customer_locations = (
        df.groupby("customer_id")["location"]
        .transform(lambda x: x.mode().iloc[0] if not x.mode().empty else "Unknown")
    )

    df["customer_avg_amount"] = customer_avg
    df["customer_txn_count"] = customer_count
    df["amount_deviation_from_customer_avg"] = df["amount"] - df["customer_avg_amount"]
    df["merchant_txn_count"] = merchant_count
    df["is_new_merchant"] = df["merchant_txn_count"].apply(lambda x: 1 if x == 1 else 0)
    df["customer_category_count"] = category_count
    df["is_unusual_category"] = df["customer_category_count"].apply(lambda x: 1 if x == 1 else 0)
    df["is_location_mismatch"] = (df["location"] != customer_locations).astype(int)

    return df

def build_features(df: pd.DataFrame) -> pd.DataFrame:
    df = build_behavior_features(df)
    return df[FEATURE_COLUMNS].fillna(0).copy()