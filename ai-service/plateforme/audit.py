"""Journal d'audit en base PostgreSQL (carte 1.3). Remplace le bouchon `AuditEnMemoire`.

Respecte `ServiceAudit` (contracts/plateforme.py) : uniquement `enregistrer` et `lister`.
La table `journal_audit` (migration 010) refuse elle-même UPDATE, DELETE et TRUNCATE.
"""
import os
from urllib.parse import quote_plus

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from contracts.plateforme import EntreeAudit, Role

_COLONNES = "horodatage, acteur_id, acteur_role, action, objet_type, objet_id, details"


class AuditPostgres:
    """Journal en ajout seul : aucune méthode pour modifier ou supprimer une entrée."""

    def __init__(self, dsn: str) -> None:
        self._dsn = dsn

    def enregistrer(self, entree: EntreeAudit) -> int:
        with psycopg.connect(self._dsn) as conn:
            ligne = conn.execute(
                f"INSERT INTO journal_audit ({_COLONNES}) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id",
                (
                    entree.horodatage,
                    entree.acteur_id,
                    entree.acteur_role.value if entree.acteur_role else None,
                    entree.action,
                    entree.objet_type,
                    entree.objet_id,
                    Jsonb(entree.details),
                ),
            ).fetchone()
        return ligne[0]

    def lister(
        self, *, acteur_id: str | None = None, action: str | None = None, limite: int = 50
    ) -> list[EntreeAudit]:
        conditions, valeurs = [], []
        if acteur_id is not None:
            conditions.append("acteur_id = %s")
            valeurs.append(acteur_id)
        if action is not None:
            conditions.append("action = %s")
            valeurs.append(action)
        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        with psycopg.connect(self._dsn, row_factory=dict_row) as conn:
            lignes = conn.execute(
                f"SELECT {_COLONNES} FROM journal_audit {where} ORDER BY id DESC LIMIT %s",
                (*valeurs, limite),
            ).fetchall()
        return [
            EntreeAudit(**{**l, "acteur_role": Role(l["acteur_role"]) if l["acteur_role"] else None})
            for l in lignes
        ]


def dsn_depuis_env() -> str:
    """Chaîne de connexion construite à partir des variables POSTGRES_* (fichier .env ou Docker)."""
    return "postgresql://{u}:{p}@{h}:{port}/{d}".format(
        u=quote_plus(os.environ.get("POSTGRES_USER", "bni")),
        p=quote_plus(os.environ.get("POSTGRES_PASSWORD", "")),
        h=os.environ.get("POSTGRES_HOST", "localhost"),
        port=os.environ.get("POSTGRES_PORT", "5432"),
        d=os.environ.get("POSTGRES_DB", "bni"),
    )
