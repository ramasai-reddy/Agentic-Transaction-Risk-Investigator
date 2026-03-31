from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import pandas as pd

from app.services.validation_service import validate_uploaded_dataframe
from app.utils.logger import get_logger

router = APIRouter(prefix="/transactions", tags=["Transactions"])

logger = get_logger(__name__)

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)
LATEST_FILE = RAW_DIR / "latest_uploaded.csv"

@router.post("/upload")
def upload_transactions(file: UploadFile = File(...)):
    if not file.filename or not file.filename.endswith(".csv"):
        logger.warning("Rejected upload: non-CSV file")
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        with open(LATEST_FILE, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        df = pd.read_csv(LATEST_FILE)
        is_valid, message = validate_uploaded_dataframe(df)

        if not is_valid:
            logger.warning(f"CSV validation failed: {message}")
            raise HTTPException(status_code=400, detail=message)

        logger.info(f"CSV uploaded successfully with {len(df)} rows")

        return {
            "message": "File uploaded successfully",
            "rows": len(df),
            "columns": list(df.columns)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Unexpected failure during CSV upload")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")