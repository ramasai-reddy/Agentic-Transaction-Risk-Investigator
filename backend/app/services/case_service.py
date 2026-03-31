import uuid
from app.graph.workflow import build_investigation_graph

graph = build_investigation_graph()

def build_case(row, anomaly_score, triggered_rules, rule_score):
    initial_state = {
        "transaction": row.to_dict(),
        "anomaly_score": float(anomaly_score),
        "triggered_rules": triggered_rules,
        "rule_score": rule_score,
        "evidence": [],
        "summary": "",
        "rationale": "",
        "severity": "",
        "recommended_action": "",
        "needs_deep_investigation": False,
        "context_notes": []
    }

    result = graph.invoke(initial_state)

    return {
        "case_id": f"CASE_{uuid.uuid4().hex[:8].upper()}",
        "transaction_id": row["transaction_id"],
        "anomaly_score": float(anomaly_score),
        "severity": result["severity"],
        "triggered_rules": ", ".join([rule["rule_name"] for rule in triggered_rules]),
        "rule_score": rule_score,
        "investigation_depth": "Deep" if result["needs_deep_investigation"] else "Standard",
        "summary": result["summary"],
        "rationale": result["rationale"],
        "recommended_action": result["recommended_action"],
        "status": "Open"
    }