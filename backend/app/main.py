from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import gradio as gr

from app.core.database import Base, engine
from app.models.transaction import Transaction
from app.models.case import InvestigationCase
from app.api.routes_health import router as health_router
from app.api.routes_transactions import router as transactions_router
from app.api.routes_cases import router as cases_router
from app.ui.gradio_app import build_gradio_app
from app.models.run import InvestigationRun

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="Agentic Transaction Risk Investigator",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(transactions_router)
app.include_router(cases_router)

gradio_app = build_gradio_app()
app = gr.mount_gradio_app(app, gradio_app, path="/")