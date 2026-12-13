from fastapi import APIRouter, Depends

from app.comptes.dependances import utilisateur_courant
from app.schemas.api import JobStatut
from app.schemas.enums import EtatJob

# Tout compte actif connecté ; l'accès est vérifié pour toutes les routes de ce routeur.
router = APIRouter(tags=["traitements"], dependencies=[Depends(utilisateur_courant)])


@router.get("/jobs/{job_id}", response_model=JobStatut,
            summary="État d'un traitement d'ingestion")
def lire_job(job_id: str) -> JobStatut:
    # TODO (Phase 1, étape 2) : lire l'état réel dans Celery/Redis.
    return JobStatut(job_id=job_id, etat=EtatJob.EN_ATTENTE, progression=0.0)