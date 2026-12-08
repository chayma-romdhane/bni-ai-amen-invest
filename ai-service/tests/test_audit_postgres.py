"""Le vrai journal d'audit respecte le même contrat que le bouchon `AuditEnMemoire`.

Ces tests ont besoin d'une base PostgreSQL migrée (alembic upgrade head). Sans base joignable,
ils sont ignorés (skip) sur un poste de travail ; dans la CI (variable CI définie), ils s'exécutent
toujours et échouent si la base manque.
"""
import os
import uuid

import psycopg
import pytest

from contracts.plateforme import EntreeAudit, Role, ServiceAudit
from plateforme.audit import AuditPostgres, dsn_depuis_env

DSN = dsn_depuis_env()


def _base_disponible() -> bool:
    try:
        with psycopg.connect(DSN, connect_timeout=2) as conn:
            return conn.execute("SELECT to_regclass('journal_audit')").fetchone()[0] is not None
    except psycopg.OperationalError:
        return False


pytestmark = pytest.mark.skipif(
    not os.environ.get("CI") and not _base_disponible(), reason="PostgreSQL migré (table journal_audit) non joignable"
)


@pytest.fixture
def audit() -> AuditPostgres:
    return AuditPostgres(DSN)


@pytest.fixture
def acteur() -> str:
    # Le journal ne se vide jamais : chaque test utilise un acteur unique pour isoler ses lignes.
    return f"TEST-{uuid.uuid4().hex[:8]}"


def test_respecte_le_protocol_et_n_expose_aucune_modification(audit):
    assert isinstance(audit, ServiceAudit)
    assert {n for n in dir(audit) if not n.startswith("_")} == {"enregistrer", "lister"}


def test_numeros_croissants_et_plus_recentes_d_abord(audit, acteur):
    n1 = audit.enregistrer(EntreeAudit(action="compte.cree", acteur_id=acteur))
    n2 = audit.enregistrer(EntreeAudit(action="document.depose", acteur_id=acteur))
    assert n2 > n1
    assert [e.action for e in audit.lister(acteur_id=acteur)] == ["document.depose", "compte.cree"]
    assert len(audit.lister(acteur_id=acteur, limite=1)) == 1


def test_aller_retour_de_tous_les_champs(audit, acteur):
    entree = EntreeAudit(
        action="reponse.validee", acteur_id=acteur, acteur_role=Role.EXPERT,
        objet_type="reponse", objet_id="R0001",
        details={"question": "Taux de retenue ?", "score": 0.82, "categorie": 1, "sources": ["P1"]},
    )
    audit.enregistrer(entree)
    (relue,) = audit.lister(acteur_id=acteur, action="reponse.validee")
    assert relue.model_dump() == entree.model_dump()


@pytest.mark.parametrize("requete", [
    "UPDATE journal_audit SET action = 'x.y' WHERE acteur_id = %s",
    "DELETE FROM journal_audit WHERE acteur_id = %s",
])
def test_la_base_refuse_toute_modification(audit, acteur, requete):
    audit.enregistrer(EntreeAudit(action="compte.cree", acteur_id=acteur))
    with psycopg.connect(DSN) as conn, pytest.raises(psycopg.errors.InsufficientPrivilege):
        conn.execute(requete, (acteur,))
    assert len(audit.lister(acteur_id=acteur)) == 1


def test_la_base_refuse_le_vidage():
    with psycopg.connect(DSN) as conn, pytest.raises(psycopg.errors.InsufficientPrivilege):
        conn.execute("TRUNCATE journal_audit")
