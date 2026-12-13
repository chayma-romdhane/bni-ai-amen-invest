"""Sans la connexion de test : vérifie que l'inscription est réellement VALIDÉE en base.

Les autres tests s'exécutent dans une transaction annulée (voir `conftest.py`) et ne peuvent donc pas
détecter une transaction qui ne serait jamais validée. Ce test passe par la vraie dépendance
`connexion_base`, puis supprime ses lignes.
"""
import psycopg
import pytest
from fastapi.testclient import TestClient
from plateforme.audit import dsn_depuis_env

from app.comptes import courriel
from app.comptes.dependances import service_audit
from app.main import app

from .conftest import MOT_DE_PASSE, V1, CourrielEnMemoire


def test_inscription_et_connexion_validees_en_base(base_disponible, audit):
    if not base_disponible:
        pytest.skip("PostgreSQL migré (table utilisateurs) non joignable")
    matricule, email = "TEST-VALIDATION-001", "validation@exemple.test"
    app.dependency_overrides[service_audit] = lambda: audit
    try:
        with psycopg.connect(dsn_depuis_env(), autocommit=True) as admin:
            admin.execute("INSERT INTO matricules_autorises (matricule) VALUES (%s)", (matricule,))
            try:
                client = TestClient(app)
                inscription = client.post(f"{V1}/auth/inscription/employe", json={
                    "matricule": matricule, "prenom": "Test", "nom": "Validation",
                    "email": email, "mot_de_passe": MOT_DE_PASSE,
                })
                assert inscription.status_code == 201
                ligne = admin.execute(
                    "SELECT email, role FROM utilisateurs WHERE matricule = %s", (matricule,)
                ).fetchone()
                assert ligne == (email, "collaborateur")
                connexion = client.post(f"{V1}/auth/connexion",
                                        json={"email": email, "mot_de_passe": MOT_DE_PASSE})
                assert connexion.status_code == 200
            finally:
                admin.execute("DELETE FROM utilisateurs WHERE matricule = %s", (matricule,))
                admin.execute("DELETE FROM matricules_autorises WHERE matricule = %s", (matricule,))
    finally:
        app.dependency_overrides.clear()


def test_demande_expert_et_decision_validees_en_base(base_disponible, audit):
    """R5 et R6 avec la vraie connexion : la demande, la notification et la décision sont validées."""
    if not base_disponible:
        pytest.skip("PostgreSQL migré (table utilisateurs) non joignable")
    matricule, email_comite, email_expert = (
        "TEST-VALIDATION-C01", "comite-validation@exemple.test", "expert-validation@exemple.test"
    )
    app.dependency_overrides[service_audit] = lambda: audit
    app.dependency_overrides[courriel.service_courriel] = CourrielEnMemoire
    try:
        with psycopg.connect(dsn_depuis_env(), autocommit=True) as admin:
            admin.execute(
                "INSERT INTO matricules_autorises (matricule, comite) VALUES (%s, true)", (matricule,)
            )
            try:
                client = TestClient(app)
                client.post(f"{V1}/auth/inscription/employe", json={
                    "matricule": matricule, "prenom": "Salma", "nom": "Comite",
                    "email": email_comite, "mot_de_passe": MOT_DE_PASSE,
                })
                jeton = client.post(f"{V1}/auth/connexion", json={
                    "email": email_comite, "mot_de_passe": MOT_DE_PASSE,
                }).json()["access_token"]
                en_tetes = {"Authorization": f"Bearer {jeton}"}

                demande = client.post(f"{V1}/auth/inscription/expert", json={
                    "prenom": "Eya", "nom": "Expert", "email": email_expert,
                    "specialite": "juridique", "mot_de_passe": MOT_DE_PASSE,
                })
                assert demande.status_code == 201
                expert_id = demande.json()["utilisateur"]["id"]
                assert admin.execute(
                    "SELECT statut FROM utilisateurs WHERE id = %s", (expert_id,)
                ).fetchone() == ("en_attente",)
                assert admin.execute(
                    "SELECT count(*) FROM notifications WHERE objet_id = %s AND NOT lue", (expert_id,)
                ).fetchone() == (1,)

                accepte = client.post(f"{V1}/comptes-experts/{expert_id}/accepter", headers=en_tetes)
                assert accepte.status_code == 200
                assert admin.execute(
                    "SELECT statut FROM utilisateurs WHERE id = %s", (expert_id,)
                ).fetchone() == ("actif",)
                assert admin.execute(
                    "SELECT count(*) FROM notifications WHERE objet_id = %s AND lue", (expert_id,)
                ).fetchone() == (1,)

                autre = client.post(f"{V1}/auth/inscription/expert", json={
                    "prenom": "Ali", "nom": "Refuse", "email": "refuse-validation@exemple.test",
                    "specialite": "fiscale", "mot_de_passe": MOT_DE_PASSE,
                }).json()["utilisateur"]["id"]
                refuse = client.post(f"{V1}/comptes-experts/{autre}/refuser", headers=en_tetes)
                assert refuse.status_code == 200
                assert admin.execute(
                    "SELECT count(*) FROM utilisateurs WHERE id = %s", (autre,)
                ).fetchone() == (0,)
            finally:
                admin.execute(
                    "DELETE FROM utilisateurs WHERE email IN (%s, %s, %s)",
                    (email_comite, email_expert, "refuse-validation@exemple.test"),
                )
                admin.execute("DELETE FROM matricules_autorises WHERE matricule = %s", (matricule,))
    finally:
        app.dependency_overrides.clear()