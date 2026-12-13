"""seul le comité voit les documents pas encore validés.

Ces tests n'ont pas besoin de la base : le profil de l'utilisateur est fourni directement.
"""
import pytest
from contracts.plateforme import Role
from contracts.stubs import utilisateur_factice
from fastapi.testclient import TestClient

from app.comptes.dependances import utilisateur_courant
from app.main import app

V1 = "/api/v1"
PUBLIE = "D0001"
EN_ATTENTE = "D0004"


@pytest.fixture
def client_en_tant_que():
    """Renvoie une fonction `client_en_tant_que(role)` : un client connecté avec ce profil."""
    def _client(role: Role) -> TestClient:
        app.dependency_overrides[utilisateur_courant] = lambda: utilisateur_factice(role)
        return TestClient(app)
    yield _client
    app.dependency_overrides.clear()


@pytest.mark.parametrize("role", [Role.COLLABORATEUR, Role.EXPERT])
def test_liste_sans_document_en_attente_pour_collaborateur_et_expert(client_en_tant_que, role):
    corps = client_en_tant_que(role).get(f"{V1}/documents").json()
    assert corps["total"] >= 1
    assert all(d["statut_publication"] == "publie" for d in corps["items"])
    assert EN_ATTENTE not in {d["id"] for d in corps["items"]}


@pytest.mark.parametrize("role", [Role.COLLABORATEUR, Role.EXPERT])
def test_filtre_en_attente_demande_par_un_non_comite_ne_renvoie_rien(client_en_tant_que, role):
    reponse = client_en_tant_que(role).get(
        f"{V1}/documents", params={"statut_publication": "en_attente"}
    )
    assert reponse.status_code == 200
    assert reponse.json()["total"] == 0


def test_le_comite_voit_aussi_les_documents_en_attente(client_en_tant_que):
    client = client_en_tant_que(Role.COMITE_RISQUES)
    ids = {d["id"] for d in client.get(f"{V1}/documents").json()["items"]}
    assert {PUBLIE, EN_ATTENTE} <= ids
    seuls = client.get(f"{V1}/documents", params={"statut_publication": "en_attente"}).json()
    assert seuls["total"] >= 1


@pytest.mark.parametrize("role", [Role.COLLABORATEUR, Role.EXPERT])
@pytest.mark.parametrize("suite", ["", "/fichier", "/passages", "/relations"])
def test_document_en_attente_est_introuvable_pour_un_non_comite(client_en_tant_que, role, suite):
    reponse = client_en_tant_que(role).get(f"{V1}/documents/{EN_ATTENTE}{suite}")
    assert reponse.status_code == 404
    assert reponse.json()["code"] == "document_introuvable"


@pytest.mark.parametrize("suite", ["", "/fichier", "/passages", "/relations"])
def test_document_en_attente_est_lisible_par_le_comite(client_en_tant_que, suite):
    client = client_en_tant_que(Role.COMITE_RISQUES)
    assert client.get(f"{V1}/documents/{EN_ATTENTE}{suite}").status_code == 200


@pytest.mark.parametrize("role", [Role.COLLABORATEUR, Role.EXPERT, Role.COMITE_RISQUES])
def test_document_publie_est_lisible_par_tous(client_en_tant_que, role):
    assert client_en_tant_que(role).get(f"{V1}/documents/{PUBLIE}").status_code == 200


def test_le_comite_peut_publier_un_document_en_attente(client_en_tant_que):
    client = client_en_tant_que(Role.COMITE_RISQUES)
    reponse = client.post(f"{V1}/documents/{EN_ATTENTE}/publication")
    assert reponse.status_code == 200
    assert reponse.json()["statut_publication"] == "publie"