"""Le jeton du WebSocket (dans l'URL) ne doit jamais apparaître dans les journaux du serveur."""
import logging

import pytest

from app.journalisation import MasqueJeton, masquer_jeton
from app.main import app  # noqa: F401  (l'import installe le filtre sur les journaux d'uvicorn)

JETON = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ1MSJ9.abc-DEF_123"


@pytest.mark.parametrize(("avant", "apres"), [
    (f"/api/v1/ws/questions?jeton={JETON}", "/api/v1/ws/questions?jeton=***"),
    (f"/ws/questions?langue=fr&jeton={JETON}&x=1", "/ws/questions?langue=fr&jeton=***&x=1"),
    (f'"WebSocket /ws/questions?jeton={JETON}" [accepted]',
     '"WebSocket /ws/questions?jeton=***" [accepted]'),
    ("/api/v1/documents?page=2", "/api/v1/documents?page=2"),
])
def test_masquer_jeton(avant, apres):
    assert masquer_jeton(avant) == apres


@pytest.mark.parametrize("nom", ["uvicorn.access", "uvicorn.error"])
def test_le_filtre_est_installe_une_seule_fois_sur_les_journaux_d_uvicorn(nom):
    filtres = [f for f in logging.getLogger(nom).filters if isinstance(f, MasqueJeton)]
    assert len(filtres) == 1


def test_une_ligne_d_acces_ne_contient_pas_le_jeton(caplog):
    with caplog.at_level(logging.INFO, logger="uvicorn.access"):
        logging.getLogger("uvicorn.access").info(
            '%s - "%s %s HTTP/%s" %d',
            "127.0.0.1:5000", "GET", f"/api/v1/ws/questions?jeton={JETON}", "1.1", 101,
        )
    assert JETON not in caplog.text
    assert "jeton=***" in caplog.text


def test_une_ligne_websocket_d_uvicorn_ne_contient_pas_le_jeton(caplog):
    with caplog.at_level(logging.INFO, logger="uvicorn.error"):
        logging.getLogger("uvicorn.error").info(
            '%s - "WebSocket %s" [accepted]', "127.0.0.1:5000",
            f"/api/v1/ws/questions?jeton={JETON}",
        )
    assert JETON not in caplog.text