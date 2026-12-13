"""Droits par route et par profil (carte 1.2, tableau « Droits par route » de contrats-plateforme.md).

Les trois comptes de test (collaborateur, expert, comité) sont créés par l'API, avec de vrais jetons.
"""
import pytest

from .conftest import V1

PROFILS = ("collaborateur", "expert", "comite")
TOUS = PROFILS
COMITE_SEUL = ("comite",)

DOC_EN_ATTENTE = "D0004"
FICHIER_PDF = {"file": ("test.pdf", b"contenu", "application/pdf")}

# (méthode, chemin, arguments de la requête, profils autorisés)
ROUTES = [
    ("GET", "/auth/moi", {}, TOUS),
    ("GET", "/referentiels", {}, TOUS),
    ("POST", "/recherche", {"json": {"requete": "impôt"}}, TOUS),
    ("POST", "/questions", {"json": {"question": "Quel est le taux de l'IS ?"}}, TOUS),
    ("GET", "/jobs/abc", {}, TOUS),
    ("GET", "/documents", {}, TOUS),
    ("GET", "/documents/D0001", {}, TOUS),
    ("GET", "/documents/D0001/fichier", {}, TOUS),
    ("GET", "/documents/D0001/passages", {}, TOUS),
    ("GET", "/documents/D0001/relations", {}, TOUS),
    ("POST", "/documents", {"files": FICHIER_PDF}, COMITE_SEUL),
    ("PATCH", f"/documents/{DOC_EN_ATTENTE}", {"json": {"titre": "Nouveau titre"}}, COMITE_SEUL),
    ("POST", f"/documents/{DOC_EN_ATTENTE}/publication", {}, COMITE_SEUL),
    ("GET", "/comptes-experts", {}, COMITE_SEUL),
]
IDENTIFIANTS = [f"{methode} {chemin}" for methode, chemin, _, _ in ROUTES]


def _appeler(client, methode, chemin, arguments, en_tetes=None):
    return client.request(methode, f"{V1}{chemin}", headers=en_tetes, **arguments)


@pytest.mark.parametrize(("methode", "chemin", "arguments", "autorises"), ROUTES, ids=IDENTIFIANTS)
def test_sans_jeton_toutes_les_routes_protegees_repondent_401(
    client, methode, chemin, arguments, autorises
):
    reponse = _appeler(client, methode, chemin, arguments)
    assert reponse.status_code == 401
    assert reponse.json()["code"] == "non_authentifie"


@pytest.mark.parametrize(("methode", "chemin", "arguments", "autorises"), ROUTES, ids=IDENTIFIANTS)
@pytest.mark.parametrize("profil", PROFILS)
def test_droits_par_profil(client, comptes_test, profil, methode, chemin, arguments, autorises):
    reponse = _appeler(client, methode, chemin, arguments, comptes_test[profil])
    if profil in autorises:
        assert reponse.status_code < 400, reponse.text
    else:
        assert reponse.status_code == 403
        assert reponse.json()["code"] == "acces_refuse"


def test_sans_jeton_l_authentification_passe_avant_la_validation(client):
    """Une requête invalide et anonyme reçoit 401, pas 422 : on ne renseigne pas un inconnu."""
    reponse = client.post(f"{V1}/recherche", json={"requete": "a"})
    assert reponse.status_code == 401


def test_jeton_mal_forme_est_refuse(client):
    reponse = client.get(f"{V1}/referentiels", headers={"Authorization": "Bearer pas-un-jeton"})
    assert reponse.status_code == 401
    assert reponse.json()["code"] == "jeton_invalide"


def test_les_routes_de_sante_restent_publiques(client):
    assert client.get("/health").status_code == 200


def test_collaborateur_refuse_ne_modifie_rien(client, comptes_test):
    """Un refus 403 sur la publication laisse le document en attente pour le comité."""
    reponse = client.post(
        f"{V1}/documents/{DOC_EN_ATTENTE}/publication", headers=comptes_test["collaborateur"]
    )
    assert reponse.status_code == 403
    detail = client.get(f"{V1}/documents/{DOC_EN_ATTENTE}", headers=comptes_test["comite"]).json()
    assert detail["statut_publication"] == "en_attente"