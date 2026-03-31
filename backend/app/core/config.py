import os

class Settings:
    APP_NAME = "Agentic Transaction Risk Investigator"
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./risk_investigator.db")

    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
    OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "60"))
    OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "10m")
    USE_LLM = os.getenv("USE_LLM", "true").lower() == "true"

settings = Settings()