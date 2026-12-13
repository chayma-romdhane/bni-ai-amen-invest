"""WebSocket des questions : authentification par le jeton de l'URL et ordre des messages."""
import time

import jwt
import pytest
from contracts.messages_ws import lire_message
from starlette.websockets import WebSocketDisconnect

from app.config import settings

from .conftest import V1

URL = f"{V1}/ws/questions"
QUESTION = {"question": "Quel est le taux de l'impôt sur les sociétés ?", "langue": "fr"}


def _jeton(en_tetes: dict) -> str:
    return en_tetes["Authorization"].removeprefix("Bearer ")


def _lire_flux(ws) -> list:
    """Lit les messages jusqu'à `fin` ou `erreur`."""
    messages = []
    while True:
        message = lire_message(ws.receive_text())
        messages.append(message)
        if message.type in ("fin", "erreur"):
            return messages


@pytest.mark.parametrize("profil", ["collaborateur", "expert", "comite"])
def test_chaque_profil_peut_poser_une_question(client, comptes_test, profil):
    with client.websocket_connect(f"{URL}?jeton={_jeton(comptes_test[profil])}") as ws:
        ws.send_json(QUESTION)
        messages = _lire_flux(ws)
    assert [m.type for m in messages] == ["etape", "sources", "texte", "score", "fin"]
    assert messages[-1].langue == "fr"


def test_plusieurs_questions_sur_la_meme_connexion(client, comptes_test):
    with client.websocket_connect(f"{URL}?jeton={_jeton(comptes_test['collaborateur'])}") as ws:
        for _ in range(2):
            ws.send_json(QUESTION)
            assert _lire_flux(ws)[-1].type == "fin"


def test_question_en_arabe_renvoie_une_reponse_en_arabe(client, comptes_test):
    with client.websocket_connect(f"{URL}?jeton={_jeton(comptes_test['expert'])}") as ws:
        ws.send_json({"question": "ما هي نسبة الضريبة ؟", "langue": "ar"})
        assert _lire_flux(ws)[-1].langue == "ar"


def test_message_invalide_donne_une_erreur_sans_fermer_la_connexion(client, comptes_test):
    with client.websocket_connect(f"{URL}?jeton={_jeton(comptes_test['collaborateur'])}") as ws:
        ws.send_text("pas du json")
        erreur = lire_message(ws.receive_text())
        assert erreur.type == "erreur" and erreur.code == "question_invalide"
        ws.send_json(QUESTION)  # la connexion fonctionne toujours
        assert _lire_flux(ws)[-1].type == "fin"


def _refus(client, url) -> tuple[str, int]:
    """Ouvre la connexion, renvoie le `code` du message d'erreur et le code de fermeture."""
    with client.websocket_connect(url) as ws:
        # On envoie une question : si l'accès n'était pas refusé, la réponse arriverait et le
        # test échouerait au lieu d'attendre indéfiniment un message qui ne vient pas.
        ws.send_json(QUESTION)
        erreur = lire_message(ws.receive_text())
        assert erreur.type == "erreur"
        with pytest.raises(WebSocketDisconnect) as fermeture:
            ws.receive_text()
    return erreur.code, fermeture.value.code


def test_sans_jeton_la_connexion_est_refusee(client):
    assert _refus(client, URL) == ("non_authentifie", 4401)


def test_jeton_invalide_est_refuse(client):
    assert _refus(client, f"{URL}?jeton=abc.def.ghi") == ("jeton_invalide", 4401)


def test_jeton_expire_est_refuse(client, comptes_test):
    me = client.get(f"{V1}/auth/moi", headers=comptes_test["collaborateur"]).json()
    passe = int(time.time()) - 3600
    jeton = jwt.encode(
        {"sub": me["id"], "role": me["role"], "iat": passe - 60, "exp": passe},
        settings.jwt_secret, algorithm="HS256",
    )
    assert _refus(client, f"{URL}?jeton={jeton}") == ("jeton_expire", 4401)


def test_jeton_d_un_compte_desactive_est_refuse(client, conn, comptes_test):
    me = client.get(f"{V1}/auth/moi", headers=comptes_test["collaborateur"]).json()
    conn.execute("UPDATE utilisateurs SET statut = 'inactif' WHERE id = %s", (me["id"],))
    url = f"{URL}?jeton={_jeton(comptes_test['collaborateur'])}"
    assert _refus(client, url) == ("jeton_invalide", 4401)