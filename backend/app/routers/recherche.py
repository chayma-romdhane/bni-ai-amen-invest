from fastapi import APIRouter

from app.schemas.api import (
    QuestionReponse,
    QuestionRequete,
    RechercheReponse,
    RechercheRequete,
)
from app.schemas.enums import Langue

router = APIRouter(tags=["recherche et questions"])


@router.post("/recherche", response_model=RechercheReponse,
             summary="Recherche de passages (lexicale, vectorielle ou hybride)")
def rechercher(requete: RechercheRequete) -> RechercheReponse:
    # TODO (Phase 2) : brancher OpenSearch + pgvector + vérification du statut dans Neo4j.
    return RechercheReponse(resultats=[], total=0, duree_ms=0)


@router.post("/questions", response_model=QuestionReponse,
             summary="Poser une question et obtenir une réponse sourcée")
def poser_question(requete: QuestionRequete) -> QuestionReponse:
    # TODO (Phase 2) : orchestrateur LangGraph + agent juridique.
    return QuestionReponse(
        reponse="Réponse factice : le moteur n'est pas encore branché.",
        citations=[], agents=[], langue=requete.langue or Langue.FR,
    )
