"""Règle : demande de compte expert, statut « en attente », notification du comité."""
import pytest

from .conftest import MOT_DE_PASSE, V1

URL = f"{V1}/auth/inscription/expert"
CONNEXION = f"{V1}/auth/connexion"


def test_demande_creee_en_attente_avec_le_message_du_cdc(demander_expert):
    reponse = demander_expert()
    assert reponse.status_code == 201
    corps = reponse.json()
    assert corps["message"] == "Votre demande a été transmise au comité des risques."
    assert corps["utilisateur"]["role"] == "expert"
    assert corps["utilisateur"]["statut"] == "en_attente"
    assert corps["utilisateur"]["specialite"] == "fiscale"
    assert corps["utilisateur"]["matricule"] is None
    assert "mot_de_passe" not in str(corps) and "hash" not in str(corps)


def test_mot_de_passe_stocke_hache(conn, demander_expert):
    demander_expert()
    hachage = conn.execute(
        "SELECT mot_de_passe_hash FROM utilisateurs WHERE email = 'expert@exemple.test'"
    ).fetchone()[0]
    assert hachage.startswith("$argon2id$") and MOT_DE_PASSE not in hachage


def test_connexion_impossible_tant_que_la_demande_est_en_attente(client, demander_expert):
    demander_expert()
    bon = client.post(CONNEXION, json={"email": "expert@exemple.test", "mot_de_passe": MOT_DE_PASSE})
    assert bon.status_code == 403 and bon.json()["code"] == "compte_en_attente"
    faux = client.post(CONNEXION, json={"email": "expert@exemple.test", "mot_de_passe": "faux-faux-faux"})
    assert faux.status_code == 401 and faux.json()["code"] == "identifiants_incorrects"


def test_chaque_membre_actif_du_comite_est_notifie(conn, creer_employe, demander_expert):
    comite_1, _ = creer_employe("TEST-C001", "comite1@exemple.test", comite=True)
    comite_2, _ = creer_employe("TEST-C002", "comite2@exemple.test", comite=True)
    inactif, _ = creer_employe("TEST-C003", "comite3@exemple.test", comite=True)
    conn.execute("UPDATE utilisateurs SET statut = 'inactif' WHERE id = %s", (inactif["id"],))
    collaborateur, _ = creer_employe("TEST-E001", "collab@exemple.test")

    expert = demander_expert().json()["utilisateur"]

    lignes = conn.execute(
        "SELECT destinataire_id::text, type, message, objet_type, objet_id, lue "
        "FROM notifications ORDER BY destinataire_id"
    ).fetchall()
    assert {ligne[0] for ligne in lignes} == {comite_1["id"], comite_2["id"]}
    assert collaborateur["id"] not in {ligne[0] for ligne in lignes}
    for _, type_, message, objet_type, objet_id, lue in lignes:
        assert type_ == "compte_expert.demande"
        assert "Eya Expert" in message and "fiscale" in message
        assert (objet_type, objet_id, lue) == ("compte", expert["id"], False)


def test_demande_acceptee_meme_sans_membre_du_comite(conn, demander_expert):
    assert demander_expert().status_code == 201
    assert conn.execute("SELECT count(*) FROM notifications").fetchone()[0] == 0


@pytest.mark.parametrize("email", ["expert@exemple.test", "  EXPERT@Exemple.TEST "])
def test_email_deja_utilise_par_une_autre_demande(demander_expert, email):
    demander_expert()
    reponse = demander_expert(email=email)
    assert reponse.status_code == 409 and reponse.json()["code"] == "email_deja_utilise"


def test_email_deja_utilise_par_un_employe(creer_employe, demander_expert):
    creer_employe("TEST-E001", "salma@exemple.test")
    reponse = demander_expert(email="salma@exemple.test")
    assert reponse.status_code == 409 and reponse.json()["code"] == "email_deja_utilise"


def test_email_enregistre_en_minuscules(conn, demander_expert):
    demander_expert(email="  Eya.Expert@Exemple.TEST ")
    assert conn.execute("SELECT email FROM utilisateurs").fetchone()[0] == "eya.expert@exemple.test"


def test_un_matricule_envoye_est_ignore(conn, demander_expert):
    reponse = demander_expert(matricule="TEST-E001")
    assert reponse.status_code == 201
    assert conn.execute("SELECT matricule FROM utilisateurs").fetchone()[0] is None


def test_specialite_juridique_acceptee(demander_expert):
    reponse = demander_expert(specialite="juridique")
    assert reponse.json()["utilisateur"]["specialite"] == "juridique"


@pytest.mark.parametrize("surcharge", [
    {"specialite": "comptable"},
    {"specialite": ""},
    {"mot_de_passe": "court"},
    {"email": "pas-un-email"},
    {"prenom": "E"},
    {"nom": " "},
])
def test_donnees_invalides_refusees(demander_expert, surcharge):
    assert demander_expert(**surcharge).status_code == 422


def test_specialite_obligatoire(client):
    corps = {"prenom": "Eya", "nom": "Expert", "email": "expert@exemple.test",
             "mot_de_passe": MOT_DE_PASSE}
    assert client.post(URL, json=corps).status_code == 422


def test_demande_inscrite_au_journal_sans_secret(demander_expert, audit):
    expert = demander_expert().json()["utilisateur"]
    entrees = audit.lister(action="compte.cree")
    assert len(entrees) == 1
    assert entrees[0].acteur_id == expert["id"] and entrees[0].acteur_role.value == "expert"
    assert entrees[0].details == {"specialite": "fiscale", "statut": "en_attente"}