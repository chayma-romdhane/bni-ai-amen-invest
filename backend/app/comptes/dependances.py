"""Dépendances FastAPI : journal d'audit et utilisateur connecté."""
from typing import Annotated

from contracts.plateforme import Role, ServiceAudit, StatutCompte, UtilisateurCourant
from fastapi import Depends, Query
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


def utilisateur_depuis_jeton(jeton: str, conn: Connection) -> UtilisateurCourant:
    """L'utilisateur du jeton, relu en base : un compte désactivé perd l'accès tout de suite.

    Commun à l'API (en-tête `Authorization`) et au WebSocket (paramètre `jeton` de l'URL).
    """
    claims = securite.lire_jeton(jeton)
    utilisateur = service.trouver_par_id(conn, claims.sub)
    if utilisateur is None or utilisateur.statut is not StatutCompte.ACTIF:
        raise ErreurMetier(401, "jeton_invalide", "Ce compte n'existe plus ou n'est plus actif.")
    return utilisateur


def utilisateur_courant(
    identifiants: Annotated[HTTPAuthorizationCredentials | None, Depends(_schema_bearer)],
    conn: Annotated[Connection, Depends(connexion_base)],
) -> UtilisateurCourant:
    """L'utilisateur connecté, d'après l'en-tête `Authorization: Bearer <jeton>`."""
    if identifiants is None:
        raise ErreurMetier(401, "non_authentifie", "Connexion requise.")
    return utilisateur_depuis_jeton(identifiants.credentials, conn)


def utilisateur_ws(
    conn: Annotated[Connection, Depends(connexion_base)],
    jeton: Annotated[str | None, Query(description="Jeton obtenu avec POST /auth/connexion")] = None,
) -> UtilisateurCourant | ErreurMetier:
    """Authentification d'un WebSocket : le navigateur ne peut pas poser d'en-tête `Authorization`,
    le jeton passe donc dans l'URL (`?jeton=...`).

    Renvoie l'erreur au lieu de la lever : avant `accept()`, une exception ferait seulement
    refuser la poignée de main, sans message lisible côté interface. La route accepte la connexion,
    envoie un message `erreur` puis la ferme.
    """
    if not jeton:
        return ErreurMetier(401, "non_authentifie", "Connexion requise.")
    try:
        return utilisateur_depuis_jeton(jeton, conn)
    except ErreurMetier as erreur:
        return erreur


def exiger_roles(*roles: Role):
    """Dépendance qui laisse passer seulement les profils donnés (403 `acces_refuse` sinon).

    Usage : `Depends(exiger_roles(Role.COMITE_RISQUES))`. Elle s'appuie sur `utilisateur_courant` :
    pas de jeton ou jeton invalide donnent donc d'abord un 401.
    """
    def verifier(
        utilisateur: Annotated[UtilisateurCourant, Depends(utilisateur_courant)],
    ) -> UtilisateurCourant:
        if utilisateur.role not in roles:
            raise ErreurMetier(
                403, "acces_refuse", "Votre profil n'a pas accès à cette ressource."
            )
        return utilisateur
    return verifier


comite_requis = exiger_roles(Role.COMITE_RISQUES)