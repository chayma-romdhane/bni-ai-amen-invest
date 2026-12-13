from fastapi import APIRouter, Depends

from app.comptes.dependances import utilisateur_courant
from app.schemas.api import (
    QuestionReponse,
    QuestionRequete,
    RechercheReponse,
    RechercheRequete,
)
from app.schemas.enums import Langue

# Tout compte actif connecté ; l'accès est vérifié pour toutes les routes de ce routeur.
router = APIRouter(tags=["recherche et questions"], dependencies=[Depends(utilisateur_courant)])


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