"""Dépendances FastAPI : journal d'audit et utilisateur connecté."""
from typing import Annotated

from contracts.plateforme import ServiceAudit, StatutCompte, UtilisateurCourant
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from plateforme.audit import AuditPostgres, dsn_depuis_env
from psycopg import Connection

from app.comptes import securite, service
from app.db import connexion_base
from app.errors import ErreurMetier

_schema_bearer = HTTPBearer(
    auto_error=False, description="Jeton obtenu avec POST /api/v1/auth/connexion"
)


def service_audit() -> ServiceAudit:
    return AuditPostgres(dsn_depuis_env())


def utilisateur_courant(
    identifiants: Annotated[HTTPAuthorizationCredentials | None, Depends(_schema_bearer)],
    conn: Annotated[Connection, Depends(connexion_base)],
) -> UtilisateurCourant:
    """L'utilisateur du jeton, relu en base : un compte désactivé perd l'accès tout de suite."""
    if identifiants is None:
        raise ErreurMetier(401, "non_authentifie", "Connexion requise.")
    claims = securite.lire_jeton(identifiants.credentials)
    utilisateur = service.trouver_par_id(conn, claims.sub)
    if utilisateur is None or utilisateur.statut is not StatutCompte.ACTIF:
        raise ErreurMetier(401, "jeton_invalide", "Ce compte n'existe plus ou n'est plus actif.")
    return utilisateur