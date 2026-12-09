"""Inscription d'un employé."""
import pytest
from contracts.plateforme import Role

from app.comptes import securite

from .conftest import V1

URL = f"{V1}/auth/inscription/employe"


def test_r1_matricule_absent_de_la_liste(client, corps_inscription, conn):
    reponse = client.post(URL, json=corps_inscription(matricule="INCONNU-9"))
    assert reponse.status_code == 403
    assert reponse.json()["code"] == "matricule_non_reconnu"
    assert reponse.json()["message"] == "Matricule non reconnu."
    assert conn.execute("SELECT count(*) FROM utilisateurs").fetchone()[0] == 0


def test_r2_matricule_deja_associe_a_un_compte(client, matricule, corps_inscription):
    matricule()
    assert client.post(URL, json=corps_inscription()).status_code == 201
    seconde = client.post(URL, json=corps_inscription(email="autre@exemple.test"))
    assert seconde.status_code == 409
    assert seconde.json()["code"] == "compte_existant"
    assert seconde.json()["details"] == {"redirection": "connexion"}


def test_r3_matricule_du_comite_donne_le_profil_comite(client, matricule, corps_inscription):
    matricule("TEST-C001", comite=True)
    reponse = client.post(URL, json=corps_inscription(matricule="TEST-C001"))
    assert reponse.status_code == 201
    assert reponse.json()["role"] == Role.COMITE_RISQUES.value
    assert reponse.json()["statut"] == "actif"


def test_r4_matricule_employe_donne_le_profil_collaborateur(client, matricule, corps_inscription):
    matricule()
    reponse = client.post(URL, json=corps_inscription())
    assert reponse.status_code == 201
    corps = reponse.json()
    assert corps["role"] == "collaborateur"
    assert corps["specialite"] is None
    assert corps["matricule"] == "TEST-E001"
    assert corps["statut"] == "actif"
    assert (corps["prenom"], corps["nom"]) == ("Amine", "Ben Salah")


def test_mot_de_passe_jamais_renvoye_ni_stocke_en_clair(client, matricule, corps_inscription, conn):
    matricule()
    reponse = client.post(URL, json=corps_inscription())
    assert "mot_de_passe" not in reponse.text and "hash" not in reponse.text
    stocke = conn.execute("SELECT mot_de_passe_hash FROM utilisateurs").fetchone()[0]
    assert stocke.startswith("$argon2id$")
    assert securite.verifier("Un-mot-de-passe-solide", stocke)


def test_email_et_matricule_sont_normalises(client, matricule, corps_inscription, conn):
    matricule()
    reponse = client.post(
        URL, json=corps_inscription(email="  Amine@Exemple.TEST ", matricule=" TEST-E001 ")
    )
    assert reponse.status_code == 201
    assert conn.execute("SELECT email FROM utilisateurs").fetchone()[0] == "amine@exemple.test"


def test_email_deja_utilise_meme_avec_une_autre_casse(client, matricule, corps_inscription):
    matricule("TEST-E001")
    matricule("TEST-E002")
    assert client.post(URL, json=corps_inscription()).status_code == 201
    seconde = client.post(
        URL, json=corps_inscription(matricule="TEST-E002", email="AMINE@exemple.test")
    )
    assert seconde.status_code == 409
    assert seconde.json()["code"] == "email_deja_utilise"


def test_echec_n_ecrit_rien_dans_le_journal(client, corps_inscription, audit):
    client.post(URL, json=corps_inscription(matricule="INCONNU-9"))
    assert audit.lister() == []


def test_creation_inscrite_au_journal_sans_secret(client, matricule, corps_inscription, audit):
    matricule()
    utilisateur = client.post(URL, json=corps_inscription()).json()
    entrees = audit.lister(action="compte.cree")
    assert len(entrees) == 1
    entree = entrees[0]
    assert entree.acteur_id == utilisateur["id"]
    assert entree.acteur_role is Role.COLLABORATEUR
    assert (entree.objet_type, entree.objet_id) == ("compte", utilisateur["id"])
    assert entree.details == {"matricule": "TEST-E001"}
    assert "Un-mot-de-passe-solide" not in entree.model_dump_json()


@pytest.mark.parametrize("champ, valeur", [
    ("mot_de_passe", "court"),
    ("mot_de_passe", "x" * 129),
    ("email", "pas-un-email"),
    ("email", "a@b"),
    ("prenom", "A"),
    ("nom", " "),
    ("matricule", "   "),
])
def test_donnees_invalides_refusees(client, matricule, corps_inscription, champ, valeur):
    matricule()
    assert client.post(URL, json=corps_inscription(**{champ: valeur})).status_code == 422


def test_champ_manquant_refuse(client, corps_inscription):
    corps = corps_inscription()
    del corps["mot_de_passe"]
    assert client.post(URL, json=corps).status_code == 422