import json
import requests
from typing import List, Dict, Any
from app.core.config import settings


def _fallback_summary(
    transaction_id: str,
    evidence: List[str],
    rule_score: int,
    anomaly_score: float,
) -> str:
    if not evidence:
        return (
            f"Transaction {transaction_id} was flagged due to anomaly detection. "
            f"Anomaly score: {round(anomaly_score, 4)}. Rule risk score: {rule_score}."
        )

    joined_evidence = "; ".join(evidence)
    return (
        f"Transaction {transaction_id} was flagged for analyst review. "
        f"Anomaly score: {round(anomaly_score, 4)}. "
        f"Rule risk score: {rule_score}. "
        f"Investigation evidence: {joined_evidence}."
    )


def _fallback_rationale(
    evidence: List[str],
    severity: str,
) -> str:
    if not evidence:
        return f"The case was assigned {severity} severity based on anomaly behavior."

    return (
        f"The case was assigned {severity} severity because the following evidence was found: "
        f"{'; '.join(evidence)}."
    )


def generate_recommended_action(severity: str) -> str:
    severity = severity.lower()

    if severity == "high":
        return "Escalate immediately for analyst review and verify transaction legitimacy."
    if severity == "medium":
        return "Review with supporting transaction history and related risk signals."
    return "Monitor and retain for observation."


def _build_prompt(
    transaction_id: str,
    evidence: List[str],
    rule_score: int,
    anomaly_score: float,
    severity: str,
) -> str:
    evidence_text = "\n".join(f"- {item}" for item in evidence) if evidence else "- No extra evidence provided"

    return f"""
You are a financial risk investigation assistant.

Your task:
Write a grounded case explanation using ONLY the facts provided below.
Do not invent missing facts.
Do not claim fraud with certainty.
Do not mention that you are an AI model.

Return valid JSON with exactly these keys:
summary
rationale
recommended_action

Case facts:
Transaction ID: {transaction_id}
Anomaly Score: {round(anomaly_score, 4)}
Rule Risk Score: {rule_score}
Severity: {severity}

Evidence:
{evidence_text}

Writing instructions:
- summary: 2 to 3 sentences, analyst-friendly
- rationale: 1 to 2 sentences explaining why it was flagged
- recommended_action: 1 sentence aligned to the severity
""".strip()


def _call_ollama_chat(prompt: str) -> str:
    url = f"{settings.OLLAMA_HOST}/api/chat"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "keep_alive": settings.OLLAMA_KEEP_ALIVE,
    }

    response = requests.post(url, json=payload, timeout=settings.OLLAMA_TIMEOUT)
    response.raise_for_status()

    data = response.json()
    return data["message"]["content"]


def generate_case_explanation(
    transaction_id: str,
    evidence: List[str],
    rule_score: int,
    anomaly_score: float,
    severity: str,
) -> Dict[str, str]:
    fallback_summary = _fallback_summary(
        transaction_id=transaction_id,
        evidence=evidence,
        rule_score=rule_score,
        anomaly_score=anomaly_score,
    )
    fallback_action = generate_recommended_action(severity)
    fallback_rationale = _fallback_rationale(evidence, severity)

    if not settings.USE_LLM:
        return {
            "summary": fallback_summary,
            "rationale": fallback_rationale,
            "recommended_action": fallback_action,
        }

    prompt = _build_prompt(
        transaction_id=transaction_id,
        evidence=evidence,
        rule_score=rule_score,
        anomaly_score=anomaly_score,
        severity=severity,
    )

    try:
        content = _call_ollama_chat(prompt)
        parsed = json.loads(content)

        summary = parsed.get("summary", fallback_summary).strip()
        rationale = parsed.get("rationale", fallback_rationale).strip()
        recommended_action = parsed.get("recommended_action", fallback_action).strip()

        return {
            "summary": summary,
            "rationale": rationale,
            "recommended_action": recommended_action,
        }

    except Exception:
        return {
            "summary": fallback_summary,
            "rationale": fallback_rationale,
            "recommended_action": fallback_action,
        }