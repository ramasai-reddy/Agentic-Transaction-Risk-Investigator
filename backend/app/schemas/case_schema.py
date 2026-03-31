from pydantic import BaseModel

class CaseResponse(BaseModel):
    case_id: str
    transaction_id: str
    anomaly_score: float
    severity: str
    triggered_rules: str
    summary: str
    recommended_action: str
    status: str

    class Config:
        from_attributes = True