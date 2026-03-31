import pandas as pd
from app.core.constants import REQUIRED_MIN_COLUMNS

def validate_uploaded_dataframe(df: pd.DataFrame) -> tuple[bool, str]:
    if df is None or df.empty:
        return False, "Uploaded CSV is empty."

    normalized_columns = {col.lower() for col in df.columns}

    for required_col in REQUIRED_MIN_COLUMNS:
        if required_col.lower() not in normalized_columns and required_col.capitalize() not in df.columns:
            return False, f"Missing required column: {required_col}"

    return True, "Validation passed."