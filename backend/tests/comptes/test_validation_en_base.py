"""Sans la connexion de test : vérifie que l'inscription est réellement VALIDÉE en base.

Les autres tests s'exécutent dans une transaction annulée et ne peuvent donc pas
détecter une transaction qui ne serait jamais validée. Ce test passe par la vraie dépendance
`connexion_base`, puis supprime ses lignes.
"""
import psycopg
import pytest
from fastapi.testclient import TestClient
from plateforme.audit import dsn_depuis_env

from app.comptes.dependances import service_audit
from app.main import app

from .conftest import MOT_DE_PASSE, V1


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