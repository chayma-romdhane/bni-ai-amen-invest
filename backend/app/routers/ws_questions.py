"""WebSocket des questions : la réponse arrive par morceaux (contrat : docs/contrats-plateforme.md §5)."""
import uuid
from typing import Annotated

from contracts.messages_ws import (
    MessageErreur,
    MessageEtape,
    MessageFin,
    MessageScore,
    MessageSources,
    MessageTexte,
    ecrire_message,
)
from contracts.plateforme import UtilisateurCourant
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from app.comptes.dependances import utilisateur_ws
from app.errors import ErreurMetier
from app.schemas.api import QuestionRequete
from app.schemas.enums import Langue

router = APIRouter(tags=["recherche et questions"])

# Code de fermeture propre à l'application (plage 4000-4999) : connexion refusée faute de jeton valide.
CODE_FERMETURE_NON_AUTHENTIFIE = 4401


@router.websocket("/ws/questions")
async def poser_question_en_flux(
    websocket: WebSocket,
    acces: Annotated[UtilisateurCourant | ErreurMetier, Depends(utilisateur_ws)],
) -> None:
    """Connexion : `/api/v1/ws/questions?jeton=<JWT>`. Tout compte actif peut poser des questions.

    Sans jeton valide, la connexion est acceptée, reçoit un message `erreur`
    (`non_authentifie`, `jeton_invalide` ou `jeton_expire`) puis est fermée avec le code 4401.
    """
    await websocket.accept()
    if isinstance(acces, ErreurMetier):
        await websocket.send_text(
            ecrire_message(MessageErreur(code=acces.code, message=acces.message))
        )
        await websocket.close(code=CODE_FERMETURE_NON_AUTHENTIFIE)
        return
    try:
        while True:
            brut = await websocket.receive_text()
            try:
                requete = QuestionRequete.model_validate_json(brut)
            except ValidationError:
                await websocket.send_text(ecrire_message(MessageErreur(
                    code="question_invalide",
                    message="Message attendu : {\"question\": \"...\", \"langue\": \"fr\"}.",
                )))
                continue
            for message in _repondre(requete):
                await websocket.send_text(ecrire_message(message))
    except WebSocketDisconnect:
        return


def _repondre(requete: QuestionRequete):
    """Réponse factice, dans l'ordre du contrat. TODO (Phase 2) : orchestrateur LangGraph."""
    yield MessageEtape(etape="recherche", libelle="Recherche des passages")
    yield MessageSources(sources=[])
    yield MessageTexte(delta="Réponse factice : le moteur n'est pas encore branché.")
    yield MessageScore(
        score=0.0, categorie=3, necessite_validation=True, regles_appliquees=["aucune_source"]
    )
    yield MessageFin(
        reponse_id=str(uuid.uuid4()), langue="ar" if requete.langue == Langue.AR else "fr"
    )