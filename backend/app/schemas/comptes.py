"""Requêtes et réponses des routes d'authentification. Les types de l'utilisateur (rôle, statut…)
viennent de ai-service/contracts/plateforme.py."""
import re
from typing import Literal

from contracts.plateforme import UtilisateurCourant
from pydantic import BaseModel, Field, field_validator

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _sans_espaces(valeur):
    return valeur.strip() if isinstance(valeur, str) else valeur


def _email_normalise(valeur):
    return valeur.strip().lower() if isinstance(valeur, str) else valeur


class InscriptionEmploye(BaseModel):
    matricule: str = Field(min_length=1, max_length=50, examples=["TEST-E001"])
    prenom: str = Field(min_length=2, max_length=100)
    nom: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=254, description="Enregistré en minuscules, sans espace autour")
    mot_de_passe: str = Field(min_length=8, max_length=128)

    _nettoyer = field_validator("matricule", "prenom", "nom", mode="before")(_sans_espaces)
    _normaliser = field_validator("email", mode="before")(_email_normalise)

    @field_validator("email")
    @classmethod
    def _format_email(cls, valeur: str) -> str:
        if not EMAIL.match(valeur):
            raise ValueError("adresse e-mail invalide")
        return valeur


class DemandeConnexion(BaseModel):
    email: str = Field(min_length=1, max_length=254)
    mot_de_passe: str = Field(min_length=1, max_length=128)

    _normaliser = field_validator("email", mode="before")(_email_normalise)


class ReponseConnexion(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(description="Durée de validité du jeton, en secondes")
    utilisateur: UtilisateurCourant