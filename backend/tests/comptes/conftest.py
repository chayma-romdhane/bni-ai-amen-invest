"""Fixtures des tests de comptes : réglages de test, API branchée sur la connexion du test."""
import pytest
from argon2 import PasswordHasher
from contracts.stubs import AuditEnMemoire
from fastapi.testclient import TestClient

from app.comptes import securite
from app.comptes.dependances import service_audit
from app.config import settings
from app.db import connexion_base
from app.main import app

V1 = "/api/v1"
MOT_DE_PASSE = "Un-mot-de-passe-solide"


@pytest.fixture(autouse=True)
def reglages_de_test(monkeypatch):
    """Secret de test (le `.env` n'est pas lu par pytest) et Argon2 léger (tests plus rapides)."""
    monkeypatch.setattr(settings, "jwt_secret", "secret-de-test-0123456789-0123456789")
    monkeypatch.setattr(
        securite, "_hasher", PasswordHasher(time_cost=1, memory_cost=8, parallelism=1)
    )


@pytest.fixture
def audit():
    return AuditEnMemoire()


@pytest.fixture
def client(conn, audit):
    """API dont la base est la connexion du test (annulée à la fin) et le journal est en mémoire.

    Le `SELECT 1` ouvre la transaction du test : les `with conn.transaction()` du code deviennent
    alors des points de sauvegarde et rien n'est validé en base.
    """
    conn.execute("SELECT 1")
    app.dependency_overrides[connexion_base] = lambda: conn
    app.dependency_overrides[service_audit] = lambda: audit
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def matricule(conn):
    def _ajouter(valeur="TEST-E001", comite=False):
        conn.execute(
            "INSERT INTO matricules_autorises (matricule, comite) VALUES (%s, %s)", (valeur, comite)
        )
        return valeur
    return _ajouter


@pytest.fixture
def corps_inscription():
    def _corps(**surcharges):
        corps = {"matricule": "TEST-E001", "prenom": "Amine", "nom": "Ben Salah",
                 "email": "amine@exemple.test", "mot_de_passe": MOT_DE_PASSE}
        return {**corps, **surcharges}
    return _corps