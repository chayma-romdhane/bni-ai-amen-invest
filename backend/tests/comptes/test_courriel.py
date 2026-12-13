"""Envoi des e-mails : journal sans SMTP, envoi SMTP, échec sans conséquence."""
import logging
import smtplib

from app.comptes import courriel
from app.config import settings


def test_sans_smtp_l_email_est_ecrit_dans_les_logs(monkeypatch, caplog):
    monkeypatch.setattr(settings, "smtp_host", "")
    with caplog.at_level(logging.INFO, logger="bni.courriel"):
        assert courriel.CourrielSmtp().envoyer("a@exemple.test", "Sujet", "Corps") is True
    assert "a@exemple.test" in caplog.text and "Sujet" in caplog.text and "Corps" in caplog.text


def test_avec_smtp_l_email_est_envoye(monkeypatch):
    envoyes = []

    class FauxSmtp:
        def __init__(self, hote, port, timeout):
            envoyes.append(("connexion", hote, port, timeout))

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def send_message(self, message):
            envoyes.append(("message", message))

    monkeypatch.setattr(settings, "smtp_host", "smtp.exemple.test")
    monkeypatch.setattr(settings, "smtp_port", 2525)
    monkeypatch.setattr(settings, "smtp_from", "noreply@exemple.test")
    monkeypatch.setattr(smtplib, "SMTP", FauxSmtp)

    assert courriel.CourrielSmtp().envoyer("a@exemple.test", "Sujet", "Corps") is True

    assert envoyes[0] == ("connexion", "smtp.exemple.test", 2525, 5)
    message = envoyes[1][1]
    assert (message["To"], message["From"], message["Subject"]) == (
        "a@exemple.test", "noreply@exemple.test", "Sujet"
    )
    assert message.get_content().strip() == "Corps"


def test_echec_d_envoi_ne_leve_pas_d_exception(monkeypatch, caplog):
    def refuse(*_args, **_kwargs):
        raise ConnectionRefusedError("SMTP injoignable")

    monkeypatch.setattr(settings, "smtp_host", "smtp.exemple.test")
    monkeypatch.setattr(smtplib, "SMTP", refuse)
    with caplog.at_level(logging.ERROR, logger="bni.courriel"):
        assert courriel.CourrielSmtp().envoyer("a@exemple.test", "Sujet", "Corps") is False
    assert "Échec d'envoi" in caplog.text


def test_la_decision_du_comite_reste_enregistree_si_l_envoi_echoue(
    client, conn, creer_employe, demander_expert, monkeypatch
):
    """Cas réel : le comité accepte, le serveur SMTP est en panne."""
    from app.main import app

    _, en_tetes = creer_employe("TEST-C001", "comite@exemple.test", comite=True)
    expert = demander_expert().json()["utilisateur"]

    def refuse(*_args, **_kwargs):
        raise ConnectionRefusedError("SMTP injoignable")

    monkeypatch.setattr(settings, "smtp_host", "smtp.exemple.test")
    monkeypatch.setattr(smtplib, "SMTP", refuse)
    app.dependency_overrides[courriel.service_courriel] = courriel.CourrielSmtp

    reponse = client.post(f"/api/v1/comptes-experts/{expert['id']}/accepter", headers=en_tetes)

    assert reponse.status_code == 200 and reponse.json()["statut"] == "actif"
    assert conn.execute(
        "SELECT statut FROM utilisateurs WHERE id = %s", (expert["id"],)
    ).fetchone()[0] == "actif"


def test_textes_des_mails():
    sujet, corps = courriel.courriel_activation("Eya")
    assert sujet == "Votre compte est activé" and corps.startswith("Bonjour Eya,")
    sujet, corps = courriel.courriel_refus("Eya", "Hors périmètre")
    assert sujet == "Votre demande de compte a été refusée" and "Motif : Hors périmètre" in corps
    assert "Motif" not in courriel.courriel_refus("Eya", None)[1]