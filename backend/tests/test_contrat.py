import pytest
from contracts.plateforme import Role
from contracts.stubs import utilisateur_factice
from fastapi.testclient import TestClient

from app.comptes.dependances import utilisateur_courant
from app.main import app

client = TestClient(app)
V1 = "/api/v1"


@pytest.fixture(autouse=True)
def comite_connecte():
    """Ces tests vérifient le contrat des données, pas les droits (voir tests/comptes/test_droits.py) :
    on se connecte en tant que comité, qui a accès à tout, sans passer par la base."""
    app.dependency_overrides[utilisateur_courant] = lambda: utilisateur_factice(Role.COMITE_RISQUES)
    yield
    app.dependency_overrides.pop(utilisateur_courant, None)


def test_openapi_se_genere_et_contient_les_routes():
    schema = client.get("/openapi.json").json()
    chemins = set(schema["paths"])
    attendus = {
        f"{V1}/referentiels", f"{V1}/documents", f"{V1}/documents/{{doc_id}}",
        f"{V1}/documents/{{doc_id}}/publication", f"{V1}/documents/{{doc_id}}/fichier",
        f"{V1}/documents/{{doc_id}}/passages", f"{V1}/documents/{{doc_id}}/relations",
        f"{V1}/jobs/{{job_id}}", f"{V1}/recherche", f"{V1}/questions",
    }
    assert attendus <= chemins


def test_referentiels_contiennent_9_types_de_relation():
    r = client.get(f"{V1}/referentiels").json()
    assert len(r["types_relation"]) == 9
    assert {"valeur": "fr/ar", "libelle": "fr/ar"} in r["langues"]


def test_liste_documents_paginee_et_filtree():
    r = client.get(f"{V1}/documents", params={"statut_publication": "publie"})
    assert r.status_code == 200
    corps = r.json()
    assert set(corps) == {"items", "total", "page", "page_size"}
    assert all(d["statut_publication"] == "publie" for d in corps["items"])


def test_document_introuvable_utilise_le_format_erreur():
    r = client.get(f"{V1}/documents/D9999")
    assert r.status_code == 404
    assert r.json()["code"] == "document_introuvable"


def test_identifiant_invalide_est_refuse():
    assert client.get(f"{V1}/documents/XYZ").status_code == 422


def test_filtre_avec_valeur_hors_referentiel_est_refuse():
    assert client.get(f"{V1}/documents", params={"type": "code juridique"}).status_code == 422


def test_upload_renvoie_202_avec_sha256():
    r = client.post(f"{V1}/documents", files={"file": ("a.pdf", b"contenu", "application/pdf")})
    assert r.status_code == 202
    assert len(r.json()["sha256"]) == 64


def test_publication_deja_publie_renvoie_409():
    assert client.post(f"{V1}/documents/D0001/publication").status_code == 409


def test_recherche_trop_courte_est_refusee():
    assert client.post(f"{V1}/recherche", json={"requete": "a"}).status_code == 422