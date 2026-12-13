import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import health, storage
from .errors import installer_gestion_erreurs
from .journalisation import installer_masquage_jeton
from .routers import (
    auth,
    comptes_experts,
    documents,
    jobs,
    recherche,
    referentiels,
    ws_questions,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Dans un thread : les tentatives espacées ne bloquent pas la boucle asynchrone.
    # En cas d'échec, ensure_bucket se contente d'écrire un avertissement dans les logs.
    await asyncio.to_thread(storage.ensure_bucket)
    yield


app = FastAPI(title="BNI-AI API", version="0.1.0", lifespan=lifespan)
installer_gestion_erreurs(app)
installer_masquage_jeton()
for module in (auth, comptes_experts, referentiels, documents, jobs, recherche, ws_questions):
    app.include_router(module.router, prefix="/api/v1")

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
    """État de PostgreSQL, Neo4j, MinIO, Redis et OpenSearch."""
    results = health.check_all()
    all_ok = all(v.startswith("ok") for v in results.values())
    return {"status": "ok" if all_ok else "degraded", "services": results}