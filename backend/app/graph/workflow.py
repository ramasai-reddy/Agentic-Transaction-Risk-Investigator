from langgraph.graph import StateGraph, END
from app.graph.state import InvestigationState
from app.graph.nodes import (
    load_case_context_node,
    evaluate_rule_evidence_node,
    check_investigation_depth_node,
    aggregate_evidence_node,
    assign_severity_node,
    generate_recommendation_node,
    generate_summary_node,
)

def route_after_depth_check(state: InvestigationState):
    if state["needs_deep_investigation"]:
        return "aggregate_evidence"
    return "assign_severity"

def build_investigation_graph():
    graph = StateGraph(InvestigationState)

    graph.add_node("load_case_context", load_case_context_node)
    graph.add_node("evaluate_rule_evidence", evaluate_rule_evidence_node)
    graph.add_node("check_investigation_depth", check_investigation_depth_node)
    graph.add_node("aggregate_evidence", aggregate_evidence_node)
    graph.add_node("assign_severity", assign_severity_node)
    graph.add_node("generate_recommendation", generate_recommendation_node)
    graph.add_node("generate_summary", generate_summary_node)

    graph.set_entry_point("load_case_context")
    graph.add_edge("load_case_context", "evaluate_rule_evidence")
    graph.add_edge("evaluate_rule_evidence", "check_investigation_depth")

    graph.add_conditional_edges(
        "check_investigation_depth",
        route_after_depth_check,
        {
            "aggregate_evidence": "aggregate_evidence",
            "assign_severity": "assign_severity",
        }
    )

    graph.add_edge("aggregate_evidence", "assign_severity")
    graph.add_edge("assign_severity", "generate_recommendation")
    graph.add_edge("generate_recommendation", "generate_summary")
    graph.add_edge("generate_summary", END)

    return graph.compile()