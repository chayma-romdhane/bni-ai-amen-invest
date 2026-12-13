"""Fixtures des tests de comptes : réglages de test, API branchée sur la connexion du test."""
import pytest
from argon2 import PasswordHasher
from contracts.stubs import AuditEnMemoire
from fastapi.testclient import TestClient

from app.comptes import courriel, securite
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


class CourrielEnMemoire:
    """Faux service d'e-mails : garde les messages au lieu de les envoyer."""

    def __init__(self):
        self.envoyes: list[tuple[str, str, str]] = []  # (destinataire, sujet, corps)

    def envoyer(self, destinataire: str, sujet: str, corps: str) -> bool:
        self.envoyes.append((destinataire, sujet, corps))
        return True


@pytest.fixture
def courrier():
    return CourrielEnMemoire()


@pytest.fixture
def client(conn, audit, courrier):
    """API dont la base est la connexion du test (annulée à la fin), le journal et les e-mails en mémoire.

    Le `SELECT 1` ouvre la transaction du test : les `with conn.transaction()` du code deviennent
    alors des points de sauvegarde et rien n'est validé en base.
    """
    conn.execute("SELECT 1")
    app.dependency_overrides[connexion_base] = lambda: conn
    app.dependency_overrides[service_audit] = lambda: audit
    app.dependency_overrides[courriel.service_courriel] = lambda: courrier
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


@pytest.fixture
def creer_employe(client, matricule):
    """Crée un employé par l'API, se connecte et renvoie (compte, en-têtes d'autorisation)."""
    def _creer(valeur_matricule, email, comite=False):
        matricule(valeur_matricule, comite)
        compte = client.post(f"{V1}/auth/inscription/employe", json={
            "matricule": valeur_matricule, "prenom": "Salma", "nom": "Test",
            "email": email, "mot_de_passe": MOT_DE_PASSE,
        }).json()
        jeton = client.post(f"{V1}/auth/connexion", json={
            "email": email, "mot_de_passe": MOT_DE_PASSE,
        }).json()["access_token"]
        return compte, {"Authorization": f"Bearer {jeton}"}
    return _creer


@pytest.fixture
def demander_expert(client):
    """Envoie le formulaire d'inscription d'un expert et renvoie la réponse HTTP."""
    def _demander(email="expert@exemple.test", **surcharges):
        corps = {"prenom": "Eya", "nom": "Expert", "email": email, "specialite": "fiscale",
                 "mot_de_passe": MOT_DE_PASSE, **surcharges}
        return client.post(f"{V1}/auth/inscription/expert", json=corps)
    return _demander

@pytest.fixture
def comptes_test(client, creer_employe, demander_expert):
    """Un compte de test de chaque profil, avec son en-tête d'autorisation.

    Renvoie `{"collaborateur": {...}, "expert": {...}, "comite": {...}}` : chaque valeur est un
    dictionnaire d'en-têtes `{"Authorization": "Bearer ..."}` à passer à `client.get(..., headers=...)`.
    Les matricules sont fictifs (`TEST-...`) : aucune vraie liste n'est utilisée.
    """
    _, comite = creer_employe("TEST-C001", "comite@exemple.test", comite=True)
    _, collaborateur = creer_employe("TEST-E001", "collab@exemple.test")
    demande = demander_expert("expert@exemple.test").json()["utilisateur"]
    client.post(f"{V1}/comptes-experts/{demande['id']}/accepter", headers=comite)
    jeton = client.post(f"{V1}/auth/connexion", json={
        "email": "expert@exemple.test", "mot_de_passe": MOT_DE_PASSE,
    }).json()["access_token"]
    return {
        "collaborateur": collaborateur,
        "expert": {"Authorization": f"Bearer {jeton}"},
        "comite": comite,
    }