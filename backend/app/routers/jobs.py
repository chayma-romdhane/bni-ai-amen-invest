from fastapi import APIRouter

from app.schemas.api import JobStatut
from app.schemas.enums import EtatJob

router = APIRouter(tags=["traitements"])


@router.get("/jobs/{job_id}", response_model=JobStatut,
            summary="État d'un traitement d'ingestion")
def lire_job(job_id: str) -> JobStatut:
    # TODO (Phase 1, étape 2) : lire l'état réel dans Celery/Redis.
    return JobStatut(job_id=job_id, etat=EtatJob.EN_ATTENTE, progression=0.0)
