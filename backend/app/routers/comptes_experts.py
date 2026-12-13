"""Page « Demandes de comptes experts » du comité des risques."""
from typing import Annotated

from contracts.plateforme import EntreeAudit, ServiceAudit, UtilisateurCourant
from fastapi import APIRouter, Depends
from psycopg import Connection

from app.comptes import courriel, service
from app.comptes.dependances import comite_requis, service_audit
from app.db import connexion_base
from app.schemas.api import ErreurAPI
from app.schemas.comptes import DemandeCompteExpert, RefusCompteExpert

router = APIRouter(prefix="/comptes-experts", tags=["comptes experts"])

Base = Annotated[Connection, Depends(connexion_base)]
Audit = Annotated[ServiceAudit, Depends(service_audit)]
Courriel = Annotated[courriel.ServiceCourriel, Depends(courriel.service_courriel)]
Comite = Annotated[UtilisateurCourant, Depends(comite_requis)]

_REPONSES = {
    401: {"model": ErreurAPI, "description": "Jeton absent, invalide ou expiré"},
    403: {"model": ErreurAPI, "description": "Réservé au comité des risques"},
    404: {"model": ErreurAPI, "description": "Demande introuvable"},
    409: {"model": ErreurAPI, "description": "Demande déjà traitée"},
}


@router.get("", response_model=list[DemandeCompteExpert],
            summary="Demandes de comptes experts en attente",
            responses={k: v for k, v in _REPONSES.items() if k in (401, 403)})
def lister_demandes(_: Comite, conn: Base) -> list[DemandeCompteExpert]:
    return service.lister_demandes_experts(conn)


@router.post("/{demande_id}/accepter", response_model=UtilisateurCourant,
             summary="Accepter la demande : le compte devient actif et l'expert est prévenu par e-mail",
             responses=_REPONSES)
def accepter(demande_id: str, comite: Comite, conn: Base, audit: Audit,
             envoi: Courriel) -> UtilisateurCourant:
    expert = service.accepter_expert(conn, demande_id)
    audit.enregistrer(EntreeAudit(
        acteur_id=comite.id, acteur_role=comite.role, action="compte.valide",
        objet_type="compte", objet_id=expert.id,
        details={"specialite": expert.specialite.value},
    ))
    sujet, corps = courriel.courriel_activation(expert.prenom)
    envoi.envoyer(expert.email, sujet, corps)
    return expert


@router.post("/{demande_id}/refuser", response_model=DemandeCompteExpert,
             summary="Refuser la demande : le compte n'est pas créé et l'expert est prévenu par e-mail",
             responses=_REPONSES)
def refuser(demande_id: str, comite: Comite, conn: Base, audit: Audit, envoi: Courriel,
            decision: RefusCompteExpert | None = None) -> DemandeCompteExpert:
    motif = (decision.motif if decision else None) or None
    demande = service.refuser_expert(conn, demande_id)
    audit.enregistrer(EntreeAudit(
        acteur_id=comite.id, acteur_role=comite.role, action="compte.refuse",
        objet_type="compte", objet_id=demande.id,
        details={"specialite": demande.specialite.value, "motif": motif},
    ))
    sujet, corps = courriel.courriel_refus(demande.prenom, motif)
    envoi.envoyer(demande.email, sujet, corps)
    return demande