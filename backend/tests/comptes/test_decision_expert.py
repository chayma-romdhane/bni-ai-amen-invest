"""Règle : le comité accepte ou refuse une demande d'expert ; droits d'accès à cette page."""
import uuid

import pytest

from .conftest import MOT_DE_PASSE, V1

LISTE = f"{V1}/comptes-experts"
CONNEXION = f"{V1}/auth/connexion"
MOI = f"{V1}/auth/moi"


@pytest.fixture
def comite(creer_employe):
    return creer_employe("TEST-C001", "comite@exemple.test", comite=True)


@pytest.fixture
def demande(demander_expert):
    """La demande d'un expert en attente (réponse JSON de l'inscription)."""
    return demander_expert().json()["utilisateur"]


def _accepter(client, en_tetes, demande_id):
    return client.post(f"{LISTE}/{demande_id}/accepter", headers=en_tetes)


def _refuser(client, en_tetes, demande_id, **corps):
    return client.post(f"{LISTE}/{demande_id}/refuser", headers=en_tetes, json=corps or None)


def _connecter(client, email="expert@exemple.test"):
    return client.post(CONNEXION, json={"email": email, "mot_de_passe": MOT_DE_PASSE})


# ------------------------------------------------------------------ Droits


def test_liste_refusee_sans_jeton(client):
    reponse = client.get(LISTE)
    assert reponse.status_code == 401 and reponse.json()["code"] == "non_authentifie"


def test_liste_refusee_a_un_collaborateur(client, creer_employe):
    _, en_tetes = creer_employe("TEST-E001", "collab@exemple.test")
    reponse = client.get(LISTE, headers=en_tetes)
    assert reponse.status_code == 403 and reponse.json()["code"] == "acces_refuse"


def test_decisions_refusees_a_un_collaborateur_sans_rien_changer(
    client, conn, creer_employe, demande, courrier
):
    _, en_tetes = creer_employe("TEST-E001", "collab@exemple.test")
    assert _accepter(client, en_tetes, demande["id"]).status_code == 403
    assert _refuser(client, en_tetes, demande["id"]).status_code == 403
    statut = conn.execute("SELECT statut FROM utilisateurs WHERE email = 'expert@exemple.test'")
    assert statut.fetchone()[0] == "en_attente"
    assert courrier.envoyes == []


def test_un_expert_actif_n_a_pas_acces_a_la_page(client, comite, demande):
    _, en_tetes_comite = comite
    _accepter(client, en_tetes_comite, demande["id"])
    jeton = _connecter(client).json()["access_token"]
    reponse = client.get(LISTE, headers={"Authorization": f"Bearer {jeton}"})
    assert reponse.status_code == 403 and reponse.json()["code"] == "acces_refuse"


# ------------------------------------------------------------------ Liste


def test_liste_des_demandes_en_attente_la_plus_ancienne_d_abord(
    client, conn, comite, demander_expert, creer_employe
):
    _, en_tetes = comite
    creer_employe("TEST-E001", "collab@exemple.test")
    premiere = demander_expert(email="premiere@exemple.test", prenom="Aya").json()["utilisateur"]
    seconde = demander_expert(email="seconde@exemple.test", prenom="Ines").json()["utilisateur"]
    deja_active = demander_expert(email="active@exemple.test").json()["utilisateur"]
    _accepter(client, en_tetes, deja_active["id"])
    conn.execute(
        "UPDATE utilisateurs SET cree_le = now() - interval '2 days' WHERE id = %s", (seconde["id"],)
    )

    reponse = client.get(LISTE, headers=en_tetes)

    assert reponse.status_code == 200
    ordre = [(d["id"], d["email"], d["specialite"]) for d in reponse.json()]
    assert ordre == [
        (seconde["id"], "seconde@exemple.test", "fiscale"),
        (premiere["id"], "premiere@exemple.test", "fiscale"),
    ]
    assert "mot_de_passe" not in reponse.text and "hash" not in reponse.text


def test_liste_vide_sans_demande(client, comite):
    assert client.get(LISTE, headers=comite[1]).json() == []


# ------------------------------------------------------------------ Acceptation


def test_acceptation_active_le_compte_et_envoie_le_mail(client, comite, demande, courrier):
    _, en_tetes = comite
    reponse = _accepter(client, en_tetes, demande["id"])
    assert reponse.status_code == 200
    assert reponse.json()["id"] == demande["id"] and reponse.json()["statut"] == "actif"
    assert [(d, s) for d, s, _ in courrier.envoyes] == [
        ("expert@exemple.test", "Votre compte est activé")
    ]
    assert "Eya" in courrier.envoyes[0][2]


def test_l_expert_accepte_peut_se_connecter(client, comite, demande):
    _accepter(client, comite[1], demande["id"])
    connexion = _connecter(client)
    assert connexion.status_code == 200
    jeton = connexion.json()["access_token"]
    moi = client.get(MOI, headers={"Authorization": f"Bearer {jeton}"})
    assert moi.status_code == 200
    assert moi.json()["role"] == "expert" and moi.json()["statut"] == "actif"


def test_acceptation_marque_les_notifications_lues_et_retire_la_demande(
    client, conn, comite, demande
):
    _, en_tetes = comite
    _accepter(client, en_tetes, demande["id"])
    lues = conn.execute(
        "SELECT lue FROM notifications WHERE objet_id = %s", (demande["id"],)
    ).fetchall()
    assert lues == [(True,)]
    assert client.get(LISTE, headers=en_tetes).json() == []


def test_acceptation_inscrite_au_journal(client, comite, demande, audit):
    compte_comite, en_tetes = comite
    _accepter(client, en_tetes, demande["id"])
    entree = audit.lister(action="compte.valide")[0]
    assert entree.acteur_id == compte_comite["id"] and entree.acteur_role.value == "comite_risques"
    assert (entree.objet_type, entree.objet_id) == ("compte", demande["id"])
    assert entree.details == {"specialite": "fiscale"}


def test_deuxieme_acceptation_refusee_et_un_seul_mail(client, comite, demande, courrier):
    _, en_tetes = comite
    _accepter(client, en_tetes, demande["id"])
    seconde = _accepter(client, en_tetes, demande["id"])
    assert seconde.status_code == 409 and seconde.json()["code"] == "demande_deja_traitee"
    assert len(courrier.envoyes) == 1


def test_refus_apres_acceptation_impossible(client, conn, comite, demande):
    _, en_tetes = comite
    _accepter(client, en_tetes, demande["id"])
    reponse = _refuser(client, en_tetes, demande["id"])
    assert reponse.status_code == 409 and reponse.json()["code"] == "demande_deja_traitee"
    assert conn.execute("SELECT count(*) FROM utilisateurs WHERE role = 'expert'").fetchone()[0] == 1


# ------------------------------------------------------------------ Refus


def test_refus_ne_cree_pas_le_compte_et_envoie_le_mail(client, conn, comite, demande, courrier):
    _, en_tetes = comite
    reponse = _refuser(client, en_tetes, demande["id"])
    assert reponse.status_code == 200
    assert reponse.json()["id"] == demande["id"] and reponse.json()["email"] == "expert@exemple.test"
    assert conn.execute("SELECT count(*) FROM utilisateurs WHERE role = 'expert'").fetchone()[0] == 0
    assert [(d, s) for d, s, _ in courrier.envoyes] == [
        ("expert@exemple.test", "Votre demande de compte a été refusée")
    ]
    assert "Aucun compte n'a été créé" in courrier.envoyes[0][2]
    assert "Motif" not in courrier.envoyes[0][2]


def test_apres_un_refus_l_expert_ne_peut_pas_se_connecter(client, comite, demande):
    _refuser(client, comite[1], demande["id"])
    reponse = _connecter(client)
    assert reponse.status_code == 401 and reponse.json()["code"] == "identifiants_incorrects"


def test_apres_un_refus_l_expert_peut_refaire_une_demande(
    client, comite, demande, demander_expert
):
    _refuser(client, comite[1], demande["id"])
    assert demander_expert().status_code == 201


def test_motif_repris_dans_le_mail_et_le_journal(client, comite, demande, courrier, audit):
    _refuser(client, comite[1], demande["id"], motif="  Spécialité non couverte  ")
    assert "Motif : Spécialité non couverte" in courrier.envoyes[0][2]
    entree = audit.lister(action="compte.refuse")[0]
    assert entree.details == {"specialite": "fiscale", "motif": "Spécialité non couverte"}
    assert entree.objet_id == demande["id"]


def test_motif_vide_equivaut_a_aucun_motif(client, comite, demande, courrier, audit):
    _refuser(client, comite[1], demande["id"], motif="   ")
    assert "Motif" not in courrier.envoyes[0][2]
    assert audit.lister(action="compte.refuse")[0].details["motif"] is None


def test_motif_trop_long_refuse(client, comite, demande):
    assert _refuser(client, comite[1], demande["id"], motif="x" * 501).status_code == 422


def test_notifications_du_comite_lues_apres_refus(client, conn, comite, demande):
    _refuser(client, comite[1], demande["id"])
    lues = conn.execute(
        "SELECT lue FROM notifications WHERE objet_id = %s", (demande["id"],)
    ).fetchall()
    assert lues == [(True,)]


def test_deuxieme_refus_signale_une_demande_introuvable(client, comite, demande):
    _refuser(client, comite[1], demande["id"])
    seconde = _refuser(client, comite[1], demande["id"])
    assert seconde.status_code == 404 and seconde.json()["code"] == "demande_introuvable"


# ------------------------------------------------------------------ Identifiants invalides


@pytest.mark.parametrize("action", [_accepter, _refuser])
@pytest.mark.parametrize("identifiant", [str(uuid.uuid4()), "abc", "1"])
def test_demande_inconnue(client, comite, courrier, action, identifiant):
    reponse = action(client, comite[1], identifiant)
    assert reponse.status_code == 404 and reponse.json()["code"] == "demande_introuvable"
    assert courrier.envoyes == []


@pytest.mark.parametrize("action", [_accepter, _refuser])
def test_un_employe_n_est_pas_une_demande(client, comite, creer_employe, action):
    collaborateur, _ = creer_employe("TEST-E001", "collab@exemple.test")
    reponse = action(client, comite[1], collaborateur["id"])
    assert reponse.status_code == 404 and reponse.json()["code"] == "demande_introuvable"