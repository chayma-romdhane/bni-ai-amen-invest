"""Fixtures communes : base PostgreSQL migrée (`alembic upgrade head`), annulée après chaque test.

Sur un poste de travail sans base joignable, les tests qui utilisent `conn` sont ignorés (skip).
Dans la CI (variable CI définie), ils s'exécutent toujours et échouent si la base manque.
"""
import os

import psycopg
import pytest
from plateforme.audit import dsn_depuis_env

DSN = dsn_depuis_env()


def _base_migree() -> bool:
    try:
        with psycopg.connect(DSN, connect_timeout=2) as connexion:
            return connexion.execute("SELECT to_regclass('utilisateurs')").fetchone()[0] is not None
    except psycopg.OperationalError:
        return False


@pytest.fixture(scope="session")
def base_disponible() -> bool:
    return bool(os.environ.get("CI")) or _base_migree()


@pytest.fixture
def conn(base_disponible):
    """Connexion dont la transaction est annulée à la fin du test : la base reste intacte."""
    if not base_disponible:
        pytest.skip("PostgreSQL migré (table utilisateurs) non joignable")
    connexion = psycopg.connect(DSN)
    try:
        yield connexion
    finally:
        connexion.rollback()
        connexion.close()