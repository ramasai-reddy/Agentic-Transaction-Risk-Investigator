from fastapi import APIRouter, Depends, Body, HTTPException
from sqlalchemy.orm import Session
import pandas as pd
from pathlib import Path

from app.core.database import get_db
from app.services.investigation_pipeline import run_investigation
from app.services.case_repository import (
    get_all_cases,
    get_case_by_case_id,
    get_cases_by_severity,
    get_cases_by_status,
    update_case_status,
    get_all_runs,
    get_cases_by_run_id,
    get_dashboard_metrics,
    get_severity_distribution,
    get_status_distribution,
    get_rule_frequency_distribution,
)

router = APIRouter(prefix="/cases", tags=["Cases"])

LATEST_FILE = Path("data/raw/latest_uploaded.csv")

@router.post("/analyze")
def analyze_transactions(db: Session = Depends(get_db)):
    if not LATEST_FILE.exists():
        raise HTTPException(status_code=400, detail="No uploaded dataset found")

    try:
        df = pd.read_csv(LATEST_FILE)
        result = run_investigation(df, db)

        return {
            "run_id": result["run_id"],
            "total_transactions": result["total_transactions"],
            "flagged_cases_count": result["flagged_cases_count"],
            "cases": result["cases"][:20]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.get("/")
def list_cases(db: Session = Depends(get_db)):
    cases = get_all_cases(db)
    return [
        {
            "case_id": case.case_id,
            "transaction_id": case.transaction_id,
            "severity": case.severity,
            "status": case.status,
            "anomaly_score": case.anomaly_score,
            "created_at": case.created_at
        }
        for case in cases
    ]


@router.get("/filter/severity/{severity}")
def filter_cases_by_severity(severity: str, db: Session = Depends(get_db)):
    cases = get_cases_by_severity(db, severity)
    return [
        {
            "case_id": case.case_id,
            "transaction_id": case.transaction_id,
            "severity": case.severity,
            "status": case.status,
            "anomaly_score": case.anomaly_score
        }
        for case in cases
    ]

@router.get("/filter/status/{status}")
def filter_cases_by_status(status: str, db: Session = Depends(get_db)):
    cases = get_cases_by_status(db, status)
    return [
        {
            "case_id": case.case_id,
            "transaction_id": case.transaction_id,
            "severity": case.severity,
            "status": case.status,
            "anomaly_score": case.anomaly_score
        }
        for case in cases
    ]

@router.get("/dashboard/metrics")
def fetch_dashboard_metrics(db: Session = Depends(get_db)):
    return get_dashboard_metrics(db)

@router.get("/dashboard/severity-distribution")
def fetch_severity_distribution(db: Session = Depends(get_db)):
    return get_severity_distribution(db)

@router.get("/dashboard/status-distribution")
def fetch_status_distribution(db: Session = Depends(get_db)):
    return get_status_distribution(db)

@router.get("/dashboard/rule-frequency")
def fetch_rule_frequency(db: Session = Depends(get_db)):
    return get_rule_frequency_distribution(db)

@router.get("/runs")
def list_runs(db: Session = Depends(get_db)):
    runs = get_all_runs(db)
    return [
        {
            "run_id": run.run_id,
            "total_transactions": run.total_transactions,
            "flagged_cases_count": run.flagged_cases_count,
            "created_at": run.created_at
        }
        for run in runs
    ]

@router.get("/runs/{run_id}")
def fetch_cases_for_run(run_id: str, db: Session = Depends(get_db)):
    cases = get_cases_by_run_id(db, run_id)
    return [
        {
            "case_id": case.case_id,
            "transaction_id": case.transaction_id,
            "severity": case.severity,
            "status": case.status,
            "anomaly_score": case.anomaly_score,
            "rule_score": case.rule_score,
            "investigation_depth": case.investigation_depth,
            "triggered_rules": case.triggered_rules,
            "summary": case.summary,
            "rationale": case.rationale,
            "recommended_action": case.recommended_action,
            "created_at": case.created_at
        }
        for case in cases
    ]

@router.patch("/{case_id}/status")
def change_case_status(
    case_id: str,
    payload: dict = Body(...),
    db: Session = Depends(get_db)
):
    new_status = payload.get("status")

    allowed_statuses = ["Open", "Under Review", "Escalated", "False Positive", "Closed"]

    if new_status not in allowed_statuses:
        return {
            "message": "Invalid status",
            "allowed_statuses": allowed_statuses
        }

    updated_case = update_case_status(db, case_id, new_status)

    if not updated_case:
        return {"message": "Case not found"}

    return {
        "message": "Case status updated successfully",
        "case_id": updated_case.case_id,
        "new_status": updated_case.status
    }

@router.get("/{case_id}")
def fetch_case(case_id: str, db: Session = Depends(get_db)):
    case = get_case_by_case_id(db, case_id)
    if not case:
        return {"message": "Case not found"}

    return {
        "case_id": case.case_id,
        "transaction_id": case.transaction_id,
        "severity": case.severity,
        "status": case.status,
        "anomaly_score": case.anomaly_score,
        "triggered_rules": case.triggered_rules,
        "summary": case.summary,
        "recommended_action": case.recommended_action,
        "created_at": case.created_at
    }


