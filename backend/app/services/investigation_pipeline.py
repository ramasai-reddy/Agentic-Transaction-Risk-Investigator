import uuid
import pandas as pd
from sqlalchemy.orm import Session

from app.services.preprocessing import preprocess_transactions
from app.services.feature_engineering import build_features, build_behavior_features
from app.services.anomaly_model import AnomalyDetector
from app.services.rules_engine import evaluate_rules, calculate_rule_score
from app.services.case_service import build_case
from app.services.case_repository import save_transactions, save_cases, save_run
from app.utils.logger import get_logger

logger = get_logger(__name__)

def run_investigation(df: pd.DataFrame, db: Session) -> dict:
    run_id = f"RUN_{uuid.uuid4().hex[:8].upper()}"
    logger.info(f"Starting investigation run: {run_id}")

    try:
        df = preprocess_transactions(df)
        df = build_behavior_features(df)
        X = build_features(df)

        detector = AnomalyDetector()
        preds, scores = detector.fit_predict(X)

        df["anomaly_pred"] = preds
        df["anomaly_score"] = scores

        flagged_cases = []
        severity_map = {}
        rule_score_map = {}

        for _, row in df.iterrows():
            triggered_rules = evaluate_rules(row)
            rule_score = calculate_rule_score(triggered_rules)
            is_model_flagged = row["anomaly_pred"] == -1

            if is_model_flagged or len(triggered_rules) > 0:
                case = build_case(
                    row=row,
                    anomaly_score=row["anomaly_score"],
                    triggered_rules=triggered_rules,
                    rule_score=rule_score
                )
                flagged_cases.append(case)
                severity_map[row["transaction_id"]] = case["severity"]
                rule_score_map[row["transaction_id"]] = rule_score

        df["is_flagged"] = df["transaction_id"].apply(
            lambda txn_id: any(case["transaction_id"] == txn_id for case in flagged_cases)
        )
        df["severity"] = df["transaction_id"].map(severity_map)
        df["rule_score"] = df["transaction_id"].map(rule_score_map).fillna(0)

        save_transactions(db, run_id, df)
        save_cases(db, run_id, flagged_cases)
        save_run(db, run_id, len(df), len(flagged_cases))

        logger.info(
            f"Completed run {run_id}: total_transactions={len(df)}, flagged_cases={len(flagged_cases)}"
        )

        return {
            "run_id": run_id,
            "total_transactions": len(df),
            "flagged_cases_count": len(flagged_cases),
            "cases": flagged_cases,
            "results_df": df
        }

    except Exception as e:
        logger.exception(f"Investigation failed for run {run_id}")
        raise RuntimeError(f"Investigation pipeline failed: {str(e)}")