from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import health

app = FastAPI(title="BNI-AI API", version="0.1.0")

# Autorise l'interface React (Vite, frontend/) à appeler l'API en développement.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def liveness() -> dict:
    """L'API tourne (ne contacte aucun autre service)."""
    return {"status": "ok"}


@app.get("/health/services")
def services() -> dict:
    """État de PostgreSQL, Neo4j et MinIO."""
    results = health.check_all()
    all_ok = all(v.startswith("ok") for v in results.values())
    return {"status": "ok" if all_ok else "degraded", "services": results}
