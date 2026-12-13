from typing import Annotated

from contracts.plateforme import EntreeAudit, ServiceAudit, UtilisateurCourant
from fastapi import APIRouter, Depends
from psycopg import Connection

from app.comptes import securite, service
from app.comptes.dependances import service_audit, utilisateur_courant
from app.db import connexion_base
from app.schemas.api import ErreurAPI
from app.schemas.comptes import (
    DemandeConnexion,
    InscriptionEmploye,
    InscriptionExpert,
    ReponseConnexion,
    ReponseInscriptionExpert,
)

router = APIRouter(prefix="/auth", tags=["authentification"])

Base = Annotated[Connection, Depends(connexion_base)]
Audit = Annotated[ServiceAudit, Depends(service_audit)]


@router.post("/inscription/employe", response_model=UtilisateurCourant, status_code=201,
             summary="Créer le compte d'un employé (matricule de la liste autorisée)",
             responses={403: {"model": ErreurAPI, "description": "Matricule non reconnu (R1)"},
                        409: {"model": ErreurAPI,
                              "description": "Compte existant (R2) ou e-mail déjà utilisé"}})
def inscrire_employe(donnees: InscriptionEmploye, conn: Base, audit: Audit) -> UtilisateurCourant:
    utilisateur = service.inscrire_employe(conn, donnees)
    audit.enregistrer(EntreeAudit(
        acteur_id=utilisateur.id, acteur_role=utilisateur.role, action="compte.cree",
        objet_type="compte", objet_id=utilisateur.id,
        details={"matricule": utilisateur.matricule},
    ))
    return utilisateur

@router.post("/inscription/expert", response_model=ReponseInscriptionExpert, status_code=201,
             summary="Demander un compte expert (validé ensuite par le comité des risques)",
             responses={409: {"model": ErreurAPI, "description": "E-mail déjà utilisé"}})
def inscrire_expert(donnees: InscriptionExpert, conn: Base, audit: Audit) -> ReponseInscriptionExpert:
    utilisateur = service.inscrire_expert(conn, donnees)
    audit.enregistrer(EntreeAudit(
        acteur_id=utilisateur.id, acteur_role=utilisateur.role, action="compte.cree",
        objet_type="compte", objet_id=utilisateur.id,
        details={"specialite": utilisateur.specialite.value, "statut": utilisateur.statut.value},
    ))
    return ReponseInscriptionExpert(
        message=service.MESSAGE_DEMANDE_TRANSMISE, utilisateur=utilisateur
    )

@router.post("/connexion", response_model=ReponseConnexion, summary="Se connecter",
             responses={401: {"model": ErreurAPI, "description": "Identifiants incorrects"},
                        403: {"model": ErreurAPI,
                              "description": "Compte en attente de validation ou inactif"}})
def se_connecter(demande: DemandeConnexion, conn: Base, audit: Audit) -> ReponseConnexion:
    utilisateur = service.authentifier(conn, demande.email, demande.mot_de_passe)
    jeton, duree = securite.creer_jeton(utilisateur)
    audit.enregistrer(EntreeAudit(
        acteur_id=utilisateur.id, acteur_role=utilisateur.role, action="connexion.reussie",
        objet_type="compte", objet_id=utilisateur.id,
    ))
    return ReponseConnexion(access_token=jeton, expires_in=duree, utilisateur=utilisateur)


@router.get("/moi", response_model=UtilisateurCourant, summary="Utilisateur connecté",
            responses={401: {"model": ErreurAPI, "description": "Jeton absent, invalide ou expiré"}})
def lire_moi(
    utilisateur: Annotated[UtilisateurCourant, Depends(utilisateur_courant)],
) -> UtilisateurCourant:
    return utilisateur