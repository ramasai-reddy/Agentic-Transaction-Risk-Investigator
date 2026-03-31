from typing import TypedDict, List, Dict, Any

class InvestigationState(TypedDict):
    transaction: Dict[str, Any]
    anomaly_score: float
    triggered_rules: List[Dict[str, Any]]
    rule_score: int
    evidence: List[str]
    summary: str
    rationale: str
    severity: str
    recommended_action: str
    needs_deep_investigation: bool
    context_notes: List[str]