import gradio as gr
import pandas as pd

from app.core.database import SessionLocal
from app.services.investigation_pipeline import run_investigation
from app.services.case_repository import (
    get_case_by_case_id,
    get_all_cases,
    get_cases_by_severity,
    get_cases_by_status,
    update_case_status,
    get_cases_as_dicts,
    get_all_runs,
    get_cases_by_run_id,
    get_dashboard_metrics,
    get_severity_distribution,
    get_status_distribution,
    get_rule_frequency_distribution,
)

ALLOWED_STATUSES = ["Open", "Under Review", "Escalated", "False Positive", "Closed"]
SEVERITY_OPTIONS = ["All", "High", "Medium", "Low"]
STATUS_OPTIONS = ["All", "Open", "Under Review", "Escalated", "False Positive", "Closed"]

def analyze_uploaded_file(file):
    if file is None:
        return "Please upload a CSV file.", pd.DataFrame(), pd.DataFrame()

    db = SessionLocal()

    try:
        df = pd.read_csv(file.name)
        result = run_investigation(df, db)

        summary_text = (
            f"Run ID: {result['run_id']}\n"
            f"Total Transactions: {result['total_transactions']}\n"
            f"Flagged Cases: {result['flagged_cases_count']}"
        )

        cases_df = pd.DataFrame(result["cases"])

        processed_view_cols = [
            "transaction_id",
            "customer_id",
            "merchant",
            "category",
            "location",
            "amount",
            "hour_of_day",
            "customer_avg_amount",
            "amount_deviation_from_customer_avg",
            "merchant_txn_count",
            "is_new_merchant",
            "is_unusual_category",
            "is_location_mismatch",
            "anomaly_score",
            "rule_score",
            "severity"
        ]

        processed_view = result["results_df"][processed_view_cols].head(100)

        if cases_df.empty:
            return summary_text, pd.DataFrame(), processed_view

        display_cols = [
            "case_id",
            "transaction_id",
            "anomaly_score",
            "rule_score",
            "investigation_depth",
            "severity",
            "triggered_rules",
            "summary",
            "rationale",
            "recommended_action",
            "status"
        ]
        cases_df = cases_df[display_cols]

        return summary_text, cases_df, processed_view

    except Exception as e:
        return f"Investigation failed: {str(e)}", pd.DataFrame(), pd.DataFrame()

    finally:
        db.close()

def get_case_detail(case_id):
    db = SessionLocal()
    try:
        case = get_case_by_case_id(db, case_id)
    finally:
        db.close()

    if not case:
        return "Case ID not found."

    return (
        f"Case ID: {case.case_id}\n"
        f"Transaction ID: {case.transaction_id}\n"
        f"Severity: {case.severity}\n"
        f"Anomaly Score: {case.anomaly_score}\n"
        f"Rule Score: {case.rule_score}\n"
        f"Triggered Rules: {case.triggered_rules}\n\n"
        f"Investigation Depth: {case.investigation_depth}\n"
        f"Summary:\n{case.summary}\n\n"
        f"Rationale:\n{case.rationale}\n\n"
        f"Recommended Action:\n{case.recommended_action}\n\n"
        f"Status: {case.status}\n"
        f"Created At: {case.created_at}"
    )

def load_all_cases():
    db = SessionLocal()
    try:
        cases = get_all_cases(db)
        cases_data = get_cases_as_dicts(cases)
    finally:
        db.close()

    if not cases_data:
        return pd.DataFrame()

    return pd.DataFrame(cases_data)

def filter_cases(severity, status):
    db = SessionLocal()
    try:
        if severity != "All" and status == "All":
            cases = get_cases_by_severity(db, severity)
        elif severity == "All" and status != "All":
            cases = get_cases_by_status(db, status)
        elif severity != "All" and status != "All":
            all_cases = get_all_cases(db)
            cases = [
                case for case in all_cases
                if case.severity == severity and case.status == status
            ]
        else:
            cases = get_all_cases(db)

        cases_data = get_cases_as_dicts(cases)
    finally:
        db.close()

    if not cases_data:
        return pd.DataFrame()

    return pd.DataFrame(cases_data)

def search_case(case_id):
    db = SessionLocal()
    try:
        case = get_case_by_case_id(db, case_id)
    finally:
        db.close()

    if not case:
        return pd.DataFrame()

    return pd.DataFrame([{
        "case_id": case.case_id,
        "transaction_id": case.transaction_id,
        "severity": case.severity,
        "status": case.status,
        "anomaly_score": case.anomaly_score,
        "rule_score": case.rule_score,
        "triggered_rules": case.triggered_rules,
        "investigation_depth": case.investigation_depth,
        "summary": case.summary,
        "rationale": case.rationale,
        "recommended_action": case.recommended_action,
        "created_at": str(case.created_at)
    }])

def change_status(case_id, new_status):
    if not case_id:
        return "Please enter a Case ID."

    db = SessionLocal()
    try:
        updated_case = update_case_status(db, case_id, new_status)
    finally:
        db.close()

    if not updated_case:
        return "Case ID not found."

    return f"Case {updated_case.case_id} updated to status: {updated_case.status}"

def build_gradio_app():
    with gr.Blocks(title="Agentic Transaction Risk Investigator") as demo:
        gr.Markdown("# Agentic Transaction Risk Investigator")
        gr.Markdown("Upload a transaction CSV, investigate cases, and manage analyst workflow.")

        gr.Markdown("## Run Investigation")
        with gr.Row():
            file_input = gr.File(file_types=[".csv"], label="Upload Transaction CSV")
            analyze_btn = gr.Button("Run Investigation")

        summary_output = gr.Textbox(label="Investigation Summary", lines=5)
        flagged_cases_output = gr.Dataframe(label="Flagged Cases")
        raw_results_output = gr.Dataframe(label="Processed Transactions Sample")

        analyze_btn.click(
            fn=analyze_uploaded_file,
            inputs=[file_input],
            outputs=[summary_output, flagged_cases_output, raw_results_output]
        )

        gr.Markdown("## Case Detail Viewer")
        with gr.Row():
            case_id_input = gr.Textbox(label="Enter Case ID")
            view_case_btn = gr.Button("View Case Detail")

        case_detail_output = gr.Textbox(label="Case Detail", lines=12)

        view_case_btn.click(
            fn=get_case_detail,
            inputs=[case_id_input],
            outputs=[case_detail_output]
        )

        gr.Markdown("## Update Case Status")
        with gr.Row():
            update_case_id_input = gr.Textbox(label="Case ID")
            status_dropdown = gr.Dropdown(ALLOWED_STATUSES, label="New Status")
            update_status_btn = gr.Button("Update Status")

        status_update_output = gr.Textbox(label="Status Update Result", lines=2)

        update_status_btn.click(
            fn=change_status,
            inputs=[update_case_id_input, status_dropdown],
            outputs=[status_update_output]
        )

        gr.Markdown("## Stored Cases Explorer")
        with gr.Row():
            load_cases_btn = gr.Button("Load All Cases")

        stored_cases_output = gr.Dataframe(label="Stored Cases")

        load_cases_btn.click(
            fn=load_all_cases,
            inputs=[],
            outputs=[stored_cases_output]
        )

        gr.Markdown("## Filter Cases")
        with gr.Row():
            severity_filter = gr.Dropdown(SEVERITY_OPTIONS, value="All", label="Severity")
            status_filter = gr.Dropdown(STATUS_OPTIONS, value="All", label="Status")
            filter_btn = gr.Button("Apply Filters")

        filtered_cases_output = gr.Dataframe(label="Filtered Cases")

        filter_btn.click(
            fn=filter_cases,
            inputs=[severity_filter, status_filter],
            outputs=[filtered_cases_output]
        )

        gr.Markdown("## Search Case by ID")
        with gr.Row():
            search_case_id_input = gr.Textbox(label="Case ID")
            search_btn = gr.Button("Search")

        search_result_output = gr.Dataframe(label="Search Result")

        search_btn.click(
            fn=search_case,
            inputs=[search_case_id_input],
            outputs=[search_result_output]
        )

        gr.Markdown("## Dashboard Analytics")

        with gr.Row():
            load_metrics_btn = gr.Button("Load Dashboard Metrics")
            load_severity_btn = gr.Button("Load Severity Distribution")
            load_status_btn = gr.Button("Load Status Distribution")
            load_rules_btn = gr.Button("Load Rule Frequency")

        metrics_output = gr.Dataframe(label="Dashboard Metrics")
        severity_output = gr.Dataframe(label="Severity Distribution")
        status_output = gr.Dataframe(label="Status Distribution")
        rules_output = gr.Dataframe(label="Rule Frequency Distribution")

        load_metrics_btn.click(
            fn=load_dashboard_metrics,
            inputs=[],
            outputs=[metrics_output]
        )

        load_severity_btn.click(
            fn=load_severity_distribution,
            inputs=[],
            outputs=[severity_output]
        )

        load_status_btn.click(
            fn=load_status_distribution,
            inputs=[],
            outputs=[status_output]
        )

        load_rules_btn.click(
            fn=load_rule_frequency,
            inputs=[],
            outputs=[rules_output]
        )

        gr.Markdown("## Run History")

        with gr.Row():
            load_runs_btn = gr.Button("Load Run History")

        runs_output = gr.Dataframe(label="Run History")

        load_runs_btn.click(
            fn=load_run_history,
            inputs=[],
            outputs=[runs_output]
        )

        gr.Markdown("## Cases by Run")

        with gr.Row():
            run_id_input = gr.Textbox(label="Enter Run ID")
            load_run_cases_btn = gr.Button("Load Cases For Run")

        run_cases_output = gr.Dataframe(label="Cases For Selected Run")

        load_run_cases_btn.click(
            fn=load_cases_for_run,
            inputs=[run_id_input],
            outputs=[run_cases_output]
        )

    return demo

def load_dashboard_metrics():
    db = SessionLocal()
    try:
        metrics = get_dashboard_metrics(db)
    finally:
        db.close()

    return pd.DataFrame([metrics])

def load_severity_distribution():
    db = SessionLocal()
    try:
        data = get_severity_distribution(db)
    finally:
        db.close()

    return pd.DataFrame(data)

def load_status_distribution():
    db = SessionLocal()
    try:
        data = get_status_distribution(db)
    finally:
        db.close()

    return pd.DataFrame(data)

def load_rule_frequency():
    db = SessionLocal()
    try:
        data = get_rule_frequency_distribution(db)
    finally:
        db.close()

    return pd.DataFrame(data)

def load_run_history():
    db = SessionLocal()
    try:
        runs = get_all_runs(db)
    finally:
        db.close()

    if not runs:
        return pd.DataFrame()

    return pd.DataFrame([
        {
            "run_id": run.run_id,
            "total_transactions": run.total_transactions,
            "flagged_cases_count": run.flagged_cases_count,
            "created_at": str(run.created_at)
        }
        for run in runs
    ])

def load_cases_for_run(run_id):
    if not run_id:
        return pd.DataFrame()

    db = SessionLocal()
    try:
        cases = get_cases_by_run_id(db, run_id)
        cases_data = get_cases_as_dicts(cases)
    finally:
        db.close()

    if not cases_data:
        return pd.DataFrame()

    return pd.DataFrame(cases_data)