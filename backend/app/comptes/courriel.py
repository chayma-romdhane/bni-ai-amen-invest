"""Envoi des e-mails de la plateforme (activation ou refus d'un compte expert).
"""
import logging
import smtplib
from email.message import EmailMessage
from typing import Protocol

from app.config import settings

journal = logging.getLogger("bni.courriel")
if not journal.handlers:
    # Uvicorn ne configure que ses propres loggers : sans ce gestionnaire, les messages de niveau
    # INFO (l'e-mail écrit dans les logs sans SMTP) seraient perdus.
    _gestionnaire = logging.StreamHandler()
    _gestionnaire.setFormatter(logging.Formatter("%(levelname)s:     %(message)s"))
    journal.addHandler(_gestionnaire)
    journal.setLevel(logging.INFO)

class ServiceCourriel(Protocol):
    def envoyer(self, destinataire: str, sujet: str, corps: str) -> bool:
        """Renvoie vrai si l'e-mail est parti (ou a été écrit dans les logs), faux sinon."""
        ...


class CourrielSmtp:
    """Envoie par SMTP si `smtp_host` est renseigné, sinon écrit dans les logs."""

    def envoyer(self, destinataire: str, sujet: str, corps: str) -> bool:
        if not settings.smtp_host:
            journal.info("E-mail (SMTP_HOST absent) à %s | %s\n%s", destinataire, sujet, corps)
            return True
        message = EmailMessage()
        message["From"] = settings.smtp_from
        message["To"] = destinataire
        message["Subject"] = sujet
        message.set_content(corps)
        try:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=5) as serveur:
                serveur.send_message(message)
        except (OSError, smtplib.SMTPException):
            journal.exception("Échec d'envoi de l'e-mail « %s » à %s", sujet, destinataire)
            return False
        return True


def service_courriel() -> ServiceCourriel:
    """Dépendance FastAPI (remplacée par un faux service dans les tests)."""
    return CourrielSmtp()


def courriel_activation(prenom: str) -> tuple[str, str]:
    """(sujet, corps) de l'e-mail envoyé à l'expert dont le compte est accepté (CDC §8.2)."""
    corps = (
        f"Bonjour {prenom},\n\nVotre compte BNI-AI est activé. Vous pouvez maintenant vous "
        "connecter avec votre adresse e-mail et votre mot de passe.\n\nLe comité des risques"
    )
    return "Votre compte est activé", corps


def courriel_refus(prenom: str, motif: str | None) -> tuple[str, str]:
    """(sujet, corps) de l'e-mail envoyé à l'expert dont la demande est refusée."""
    corps = (
        f"Bonjour {prenom},\n\nLe comité des risques n'a pas retenu votre demande de compte "
        "expert. Aucun compte n'a été créé."
    )
    if motif:
        corps += f"\n\nMotif : {motif}"
    return "Votre demande de compte a été refusée", corps + "\n\nLe comité des risques"