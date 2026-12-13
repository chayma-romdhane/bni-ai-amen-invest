"""Masque le jeton de connexion dans les journaux du serveur.

Le WebSocket des questions reçoit le jeton dans l'URL (`/ws/questions?jeton=...`) : uvicorn écrit
cette URL dans ses journaux. Un jeton lisible dans un fichier de logs permettrait de se connecter à
la place de son propriétaire pendant 8 heures. Ce filtre le remplace par `***` avant l'écriture.
"""
import logging
import re

_MOTIF = re.compile(r"([?&]jeton=)[^&\s\"']*")


def masquer_jeton(texte: str) -> str:
    return _MOTIF.sub(r"\1***", texte)


class MasqueJeton(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = masquer_jeton(record.msg)
        if isinstance(record.args, tuple):
            record.args = tuple(
                masquer_jeton(a) if isinstance(a, str) else a for a in record.args
            )
        return True


# uvicorn écrit l'URL des requêtes dans `uvicorn.access` et celle des WebSocket dans `uvicorn.error`.
JOURNAUX_UVICORN = ("uvicorn.access", "uvicorn.error")


def installer_masquage_jeton() -> None:
    for nom in JOURNAUX_UVICORN:
        journal = logging.getLogger(nom)
        if not any(isinstance(f, MasqueJeton) for f in journal.filters):
            journal.addFilter(MasqueJeton())