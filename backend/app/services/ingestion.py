import pandas as pd
from fastapi import UploadFile
from pathlib import Path
import uuid

RAW_DATA_DIR = Path("data/raw")
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

def save_uploaded_file(file: UploadFile) -> str:
    unique_name = f"{uuid.uuid4()}_{file.filename}"
    file_path = RAW_DATA_DIR / unique_name

    with open(file_path, "wb") as f:
        f.write(file.file.read())

    return str(file_path)

def load_csv(file_path: str) -> pd.DataFrame:
    return pd.read_csv(file_path)