from sqlalchemy.orm import Session
from app.models.transaction import Transaction
from app.models.case import InvestigationCase
from app.models.run import InvestigationRun
from collections import Counter

def save_transactions(db: Session, run_id: str, df):
    records = []

    try:
        for _, row in df.iterrows():
            transaction = Transaction(
                run_id=run_id,
                transaction_id=str(row.get("transaction_id")),
                customer_id=str(row.get("customer_id")) if row.get("customer_id") is not None else None,
                merchant=str(row.get("merchant")) if row.get("merchant") is not None else None,
                category=str(row.get("category")) if row.get("category") is not None else None,
                location=str(row.get("location")) if row.get("location") is not None else None,
                amount=float(row.get("amount", 0)),
                time=int(row["time"]) if "time" in row and row["time"] is not None else None,
                anomaly_score=float(row["anomaly_score"]) if "anomaly_score" in row else None,
                anomaly_pred=int(row["anomaly_pred"]) if "anomaly_pred" in row else None,
                rule_score=int(row["rule_score"]) if "rule_score" in row else 0,
                is_flagged=bool(row.get("is_flagged", False)),
                severity=row.get("severity")
            )
            records.append(transaction)

        db.add_all(records)
        db.commit()

    except Exception:
        db.rollback()
        raise

def save_cases(db: Session, run_id: str, cases: list[dict]):
    records = []

    for case in cases:
        record = InvestigationCase(
            run_id=run_id,
            case_id=case["case_id"],
            transaction_id=case["transaction_id"],
            anomaly_score=float(case["anomaly_score"]),
            rule_score=int(case.get("rule_score", 0)),
            severity=case["severity"],
            triggered_rules=case["triggered_rules"],
            investigation_depth=case.get("investigation_depth"),
            summary=case["summary"],
            rationale=case.get("rationale"),
            recommended_action=case["recommended_action"],
            status=case.get("status", "Open")
        )
        records.append(record)

    db.add_all(records)
    db.commit()

def get_all_cases(db: Session):
    return db.query(InvestigationCase).order_by(InvestigationCase.created_at.desc()).all()

def get_case_by_case_id(db: Session, case_id: str):
    return db.query(InvestigationCase).filter(InvestigationCase.case_id == case_id).first()

def get_cases_by_severity(db: Session, severity: str):
    return (
        db.query(InvestigationCase)
        .filter(InvestigationCase.severity == severity)
        .order_by(InvestigationCase.created_at.desc())
        .all()
    )

def get_cases_by_status(db: Session, status: str):
    return (
        db.query(InvestigationCase)
        .filter(InvestigationCase.status == status)
        .order_by(InvestigationCase.created_at.desc())
        .all()
    )

def update_case_status(db: Session, case_id: str, new_status: str):
    try:
        case = db.query(InvestigationCase).filter(InvestigationCase.case_id == case_id).first()

        if not case:
            return None

        case.status = new_status
        db.commit()
        db.refresh(case)
        return case

    except Exception:
        db.rollback()
        raise

def get_cases_as_dicts(cases):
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
            "created_at": str(case.created_at)
        }
        for case in cases
    ]

def save_run(db: Session, run_id: str, total_transactions: int, flagged_cases_count: int):
    run = InvestigationRun(
        run_id=run_id,
        total_transactions=total_transactions,
        flagged_cases_count=flagged_cases_count
    )
    db.add(run)
    db.commit()

def get_all_runs(db: Session):
    return db.query(InvestigationRun).order_by(InvestigationRun.created_at.desc()).all()

def get_cases_by_run_id(db: Session, run_id: str):
    return (
        db.query(InvestigationCase)
        .filter(InvestigationCase.run_id == run_id)
        .order_by(InvestigationCase.created_at.desc())
        .all()
    )

def get_dashboard_metrics(db: Session):
    total_cases = db.query(InvestigationCase).count()
    open_cases = db.query(InvestigationCase).filter(InvestigationCase.status == "Open").count()
    under_review_cases = db.query(InvestigationCase).filter(InvestigationCase.status == "Under Review").count()
    escalated_cases = db.query(InvestigationCase).filter(InvestigationCase.status == "Escalated").count()
    false_positive_cases = db.query(InvestigationCase).filter(InvestigationCase.status == "False Positive").count()
    closed_cases = db.query(InvestigationCase).filter(InvestigationCase.status == "Closed").count()

    high_cases = db.query(InvestigationCase).filter(InvestigationCase.severity == "High").count()
    medium_cases = db.query(InvestigationCase).filter(InvestigationCase.severity == "Medium").count()
    low_cases = db.query(InvestigationCase).filter(InvestigationCase.severity == "Low").count()

    total_runs = db.query(InvestigationRun).count()

    return {
        "total_runs": total_runs,
        "total_cases": total_cases,
        "open_cases": open_cases,
        "under_review_cases": under_review_cases,
        "escalated_cases": escalated_cases,
        "false_positive_cases": false_positive_cases,
        "closed_cases": closed_cases,
        "high_cases": high_cases,
        "medium_cases": medium_cases,
        "low_cases": low_cases,
    }

def get_severity_distribution(db: Session):
    return [
        {"severity": "High", "count": db.query(InvestigationCase).filter(InvestigationCase.severity == "High").count()},
        {"severity": "Medium", "count": db.query(InvestigationCase).filter(InvestigationCase.severity == "Medium").count()},
        {"severity": "Low", "count": db.query(InvestigationCase).filter(InvestigationCase.severity == "Low").count()},
    ]

def get_status_distribution(db: Session):
    statuses = ["Open", "Under Review", "Escalated", "False Positive", "Closed"]
    return [
        {"status": status, "count": db.query(InvestigationCase).filter(InvestigationCase.status == status).count()}
        for status in statuses
    ]

def get_rule_frequency_distribution(db: Session):
    cases = db.query(InvestigationCase).all()
    counter = Counter()

    for case in cases:
        if case.triggered_rules:
            rules = [rule.strip() for rule in case.triggered_rules.split(",")]
            for rule in rules:
                if rule:
                    counter[rule] += 1

    return [{"rule_name": rule, "count": count} for rule, count in counter.most_common()]