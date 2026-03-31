import pandas as pd
from app.services.preprocessing import preprocess_transactions

def test_preprocess_transactions_creates_expected_columns():
    df = pd.DataFrame({
        "amount": [100, 200],
        "time": [10000, 20000]
    })

    result = preprocess_transactions(df)

    assert "transaction_id" in result.columns
    assert "customer_id" in result.columns
    assert "hour_of_day" in result.columns
    assert "is_off_hours" in result.columns