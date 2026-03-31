import pandas as pd
from app.utils.logger import get_logger

logger = get_logger(__name__)

def preprocess_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "Amount" in df.columns:
        df = df.rename(columns={"Amount": "amount"})
    if "Time" in df.columns:
        df = df.rename(columns={"Time": "time"})

    if "transaction_id" not in df.columns:
        df["transaction_id"] = [f"TXN_{i+1}" for i in range(len(df))]

    if "customer_id" not in df.columns:
        df["customer_id"] = [f"CUST_{(i % 5) + 1}" for i in range(len(df))]

    if "merchant" not in df.columns:
        df["merchant"] = "Unknown"

    if "category" not in df.columns:
        df["category"] = "Unknown"

    if "location" not in df.columns:
        df["location"] = "Unknown"

    if "amount" not in df.columns:
        logger.error("Preprocessing failed: amount column missing")
        raise ValueError("Dataset must contain an amount column")

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)

    if "time" in df.columns:
        df["time"] = pd.to_numeric(df["time"], errors="coerce").fillna(0).astype(int)
        df["hour_of_day"] = (df["time"] // 3600) % 24
    else:
        df["time"] = 0
        df["hour_of_day"] = 12

    quantile_95 = df["amount"].quantile(0.95) if not df.empty else 0

    df["is_off_hours"] = df["hour_of_day"].apply(lambda x: 1 if x < 6 or x > 22 else 0)
    df["is_high_amount"] = df["amount"].apply(lambda x: 1 if x > quantile_95 else 0)
    df["rounded_amount_flag"] = df["amount"].apply(lambda x: 1 if x % 100 == 0 else 0)

    logger.info(f"Preprocessing completed for {len(df)} rows")
    return df