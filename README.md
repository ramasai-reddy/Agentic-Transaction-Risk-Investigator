# Agentic Transaction Risk Investigator

Agentic Transaction Risk Investigator is a full-stack AI-powered financial risk investigation platform that detects anomalous transactions, applies weighted finance-specific rules, orchestrates investigation flow with LangGraph, and generates grounded analyst-ready case summaries using a local Ollama LLM.

## Project Summary
Traditional fraud or anomaly projects often stop at prediction. This project goes further by combining anomaly detection, behavioral feature engineering, rule-based risk evaluation, workflow orchestration, and explainable AI summaries to support transaction risk investigation.

## Problem Statement
Traditional fraud or anomaly projects often stop at prediction. This project goes further by combining anomaly detection, behavioral feature engineering, rule-based risk evaluation, workflow orchestration, and explainable AI summaries to support transaction risk investigation.

## Key Features
- CSV-based transaction ingestion
- Behavioral feature engineering at customer, merchant, category, and location level
- Isolation Forest anomaly detection
- Weighted rule-based risk scoring
- LangGraph multi-step investigation workflow
- Ollama-based local LLM explanations with fallback behavior
- SQLite persistence for transactions, cases, and runs
- Analyst case review workflow with status updates
- Dashboard analytics for severity, status, rules, and run history
- Gradio user interface

## Tech Stack
- Python
- FastAPI
- Gradio
- Pandas
- Scikit-learn
- LangGraph
- Ollama
- SQLite
- SQLAlchemy
- Pytest

## Architecture

Gradio UI
   ↓
FastAPI Application
   ↓
Investigation Pipeline
   ├── Validation Service
   ├── Preprocessing
   ├── Behavioral Feature Engineering
   ├── Isolation Forest Anomaly Detection
   ├── Rule Engine
   ├── LangGraph Investigation Workflow
   └── Ollama-based LLM Explanation
   ↓
SQLite Persistence
   ├── Transactions
   ├── Cases
   └── Runs
   ↓
Dashboard Analytics and Case Review

## Project Workflow

1. Upload transaction CSV
2. Validate input data
3. Preprocess and engineer behavioral features
4. Score anomalies using Isolation Forest
5. Evaluate weighted finance rules
6. Run LangGraph investigation flow
7. Generate grounded summary and rationale with Ollama
8. Save transactions, cases, and runs to SQLite
9. Review cases and analytics in Gradio dashboard

##Setup Instructions

## Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

```
## Running Application

```bash
uvicorn app.main:app --reload
ollama pull llama3.2
pytest
```


### Sample datasets
```markdown
## Sample datasets
Use the CSV files in `data/samples/` to test the pipeline.

## Future Improvements

- Human feedback loop for false-positive learning
- Model comparison with supervised fraud classifiers
- Authentication and role-based access
- Exportable PDF investigation reports
- Automated alerts and scheduled monitoring

