from pydantic import BaseModel
from typing import Optional

class TransactionBase(BaseModel):
    transaction_id: str
    amount: float
    timestamp: Optional[str] = None

class TransactionResponse(TransactionBase):
    anomaly_score: Optional[float] = None
    is_flagged: Optional[bool] = False
    severity: Optional[str] = None

    class Config:
        from_attributes = True