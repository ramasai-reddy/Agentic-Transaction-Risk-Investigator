from app.services.llm_service import (
    generate_case_explanation,
    generate_recommended_action,
)

def load_case_context_node(state):
    txn = state["transaction"]
    context_notes = []

    amount = txn.get("amount", 0)
    hour_of_day = txn.get("hour_of_day", None)
    anomaly_score = state.get("anomaly_score", 0)
    customer_id = txn.get("customer_id", "Unknown")
    merchant = txn.get("merchant", "Unknown")
    category = txn.get("category", "Unknown")
    location = txn.get("location", "Unknown")
    customer_avg_amount = txn.get("customer_avg_amount", 0)
    customer_txn_count = txn.get("customer_txn_count", 0)
    merchant_txn_count = txn.get("merchant_txn_count", 0)

    context_notes.append(f"Transaction ID: {txn.get('transaction_id')}")
    context_notes.append(f"Customer ID: {customer_id}")
    context_notes.append(f"Merchant: {merchant}")
    context_notes.append(f"Category: {category}")
    context_notes.append(f"Location: {location}")
    context_notes.append(f"Transaction amount: ${amount}")
    context_notes.append(f"Anomaly score: {round(anomaly_score, 4)}")
    context_notes.append(f"Customer average amount: ${round(float(customer_avg_amount), 2)}")
    context_notes.append(f"Customer transaction count: {int(customer_txn_count)}")
    context_notes.append(f"Merchant transaction count: {int(merchant_txn_count)}")

    if hour_of_day is not None:
        context_notes.append(f"Transaction hour: {hour_of_day}")

    state["context_notes"] = context_notes
    return state


def evaluate_rule_evidence_node(state):
    evidence = []

    for rule in state.get("triggered_rules", []):
        evidence.append(rule["description"])

    state["evidence"] = evidence
    return state


def check_investigation_depth_node(state):
    anomaly_score = state["anomaly_score"]
    rule_score = state["rule_score"]

    if rule_score >= 2 or anomaly_score < 0:
        state["needs_deep_investigation"] = True
    else:
        state["needs_deep_investigation"] = False

    return state


def aggregate_evidence_node(state):
    evidence = state.get("evidence", [])
    context_notes = state.get("context_notes", [])

    state["evidence"] = context_notes + evidence
    return state


def assign_severity_node(state):
    anomaly_score = state["anomaly_score"]
    rule_score = state["rule_score"]

    if rule_score >= 5 or anomaly_score < -0.10:
        state["severity"] = "High"
    elif rule_score >= 2 or anomaly_score < 0:
        state["severity"] = "Medium"
    else:
        state["severity"] = "Low"

    return state


def generate_recommendation_node(state):
    state["recommended_action"] = generate_recommended_action(state["severity"])
    return state


def generate_summary_node(state):
    txn_id = state["transaction"]["transaction_id"]

    explanation = generate_case_explanation(
        transaction_id=txn_id,
        evidence=state["evidence"],
        rule_score=state["rule_score"],
        anomaly_score=state["anomaly_score"],
        severity=state["severity"],
    )

    state["summary"] = explanation["summary"]
    state["rationale"] = explanation["rationale"]
    state["recommended_action"] = explanation["recommended_action"]
    return state