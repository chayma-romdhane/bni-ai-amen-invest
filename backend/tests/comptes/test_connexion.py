"""Connexion, jeton et route /auth/moi."""
import time

import jwt
import pytest
from contracts.plateforme import Role

from app.config import settings

from .conftest import MOT_DE_PASSE, V1

CONNEXION = f"{V1}/auth/connexion"
MOI = f"{V1}/auth/moi"


@pytest.fixture
def compte(client, matricule, corps_inscription):
    """Un employé inscrit par l'API (le mot de passe est donc haché comme en production)."""
    matricule()
    return client.post(f"{V1}/auth/inscription/employe", json=corps_inscription()).json()


@pytest.fixture
def expert(conn):
    """Une demande d'expert en attente (les routes d'inscription expert viennent à la carte suivante)."""
    from app.comptes import securite

    conn.execute(
        "INSERT INTO utilisateurs (email, mot_de_passe_hash, prenom, nom, role, specialite, statut) "
        "VALUES ('expert@exemple.test', %s, 'Eya', 'Expert', 'expert', 'fiscale', 'en_attente')",
        (securite.hacher(MOT_DE_PASSE),),
    )


def _connecter(client, email="amine@exemple.test", mot_de_passe=MOT_DE_PASSE):
    return client.post(CONNEXION, json={"email": email, "mot_de_passe": mot_de_passe})


def test_connexion_reussie_renvoie_un_jeton_et_l_utilisateur(client, compte):
    reponse = _connecter(client)
    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["token_type"] == "bearer"
    assert corps["expires_in"] == 8 * 3600
    assert corps["utilisateur"]["id"] == compte["id"]
    assert corps["utilisateur"]["role"] == Role.COLLABORATEUR.value
    claims = jwt.decode(corps["access_token"], settings.jwt_secret, algorithms=["HS256"])
    assert claims["sub"] == compte["id"] and claims["role"] == "collaborateur"


def test_email_de_connexion_insensible_a_la_casse(client, compte):
    assert _connecter(client, email="  AMINE@Exemple.test ").status_code == 200


def test_connexion_inscrite_au_journal(client, compte, audit):
    _connecter(client)
    entrees = audit.lister(action="connexion.reussie")
    assert len(entrees) == 1
    assert entrees[0].acteur_id == compte["id"]
    assert entrees[0].details == {}


def test_mauvais_mot_de_passe_et_email_inconnu_donnent_la_meme_reponse(client, compte):
    mauvais_mdp = _connecter(client, mot_de_passe="Mauvais-mot-de-passe")
    inconnu = _connecter(client, email="personne@exemple.test")
    assert mauvais_mdp.status_code == inconnu.status_code == 401
    assert mauvais_mdp.json() == inconnu.json()
    assert mauvais_mdp.json()["code"] == "identifiants_incorrects"


def test_echec_de_connexion_n_ecrit_pas_de_jeton_ni_de_journal(client, compte, audit):
    _connecter(client, mot_de_passe="Mauvais-mot-de-passe")
    assert audit.lister(action="connexion.reussie") == []


def test_r5_expert_en_attente_ne_peut_pas_se_connecter(client, expert):
    reponse = _connecter(client, email="expert@exemple.test")
    assert reponse.status_code == 403
    assert reponse.json()["code"] == "compte_en_attente"
    assert "comité des risques" in reponse.json()["message"]


def test_statut_non_revele_sans_le_bon_mot_de_passe(client, expert):
    reponse = _connecter(client, email="expert@exemple.test", mot_de_passe="Mauvais-mot-de-passe")
    assert reponse.status_code == 401
    assert reponse.json()["code"] == "identifiants_incorrects"


def test_compte_inactif_refuse(client, compte, conn):
    conn.execute("UPDATE utilisateurs SET statut = 'inactif'")
    reponse = _connecter(client)
    assert reponse.status_code == 403
    assert reponse.json()["code"] == "compte_inactif"


def test_moi_avec_un_jeton_valide(client, compte):
    jeton = _connecter(client).json()["access_token"]
    reponse = client.get(MOI, headers={"Authorization": f"Bearer {jeton}"})
    assert reponse.status_code == 200
    assert reponse.json() == compte


def test_moi_sans_jeton(client):
    reponse = client.get(MOI)
    assert reponse.status_code == 401
    assert reponse.json()["code"] == "non_authentifie"


@pytest.mark.parametrize("en_tete", ["Bearer n-importe-quoi", "Basic dXNlcjpwYXNz", "Bearer"])
def test_moi_avec_un_jeton_invalide(client, en_tete):
    reponse = client.get(MOI, headers={"Authorization": en_tete})
    assert reponse.status_code == 401
    assert reponse.json()["code"] in {"jeton_invalide", "non_authentifie"}


def test_moi_avec_un_jeton_expire(client, compte):
    maintenant = int(time.time())
    jeton = jwt.encode(
        {"sub": compte["id"], "role": "collaborateur", "iat": maintenant - 7200,
         "exp": maintenant - 3600},
        settings.jwt_secret, algorithm="HS256",
    )
    reponse = client.get(MOI, headers={"Authorization": f"Bearer {jeton}"})
    assert reponse.status_code == 401
    assert reponse.json()["code"] == "jeton_expire"


def test_moi_perd_l_acces_quand_le_compte_est_desactive(client, compte, conn):
    jeton = _connecter(client).json()["access_token"]
    conn.execute("UPDATE utilisateurs SET statut = 'inactif'")
    reponse = client.get(MOI, headers={"Authorization": f"Bearer {jeton}"})
    assert reponse.status_code == 401
    assert reponse.json()["code"] == "jeton_invalide"


def test_moi_avec_un_compte_supprime(client, compte, conn):
    jeton = _connecter(client).json()["access_token"]
    conn.execute("DELETE FROM utilisateurs")
    assert client.get(MOI, headers={"Authorization": f"Bearer {jeton}"}).status_code == 401