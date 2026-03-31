import pandas as pd
from app.services.validation_service import validate_uploaded_dataframe

def test_pipeline_input_validation_smoke():
    df = pd.DataFrame({
        "transaction_id": ["TXN_1", "TXN_2"],
        "customer_id": ["C1", "C1"],
        "amount": [100, 5000],
        "time": [1000, 2000],
        "merchant": ["Amazon", "Unknown"],
        "category": ["Shopping", "Luxury"],
        "location": ["Tampa", "Miami"]
    })

    is_valid, _ = validate_uploaded_dataframe(df)
    assert is_valid is True