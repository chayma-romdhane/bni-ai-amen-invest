"""Requêtes et réponses des routes d'authentification. Les types de l'utilisateur (rôle, statut…)
viennent de ai-service/contracts/plateforme.py."""
import re
from datetime import datetime
from typing import Literal

from contracts.plateforme import Specialite, UtilisateurCourant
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

class InscriptionExpert(BaseModel):
    """Formulaire de l'expert (CDC §8.2) : pas de matricule, une spécialité."""
    prenom: str = Field(min_length=2, max_length=100)
    nom: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=254, description="Enregistré en minuscules, sans espace autour")
    specialite: Specialite
    mot_de_passe: str = Field(min_length=8, max_length=128)

    _nettoyer = field_validator("prenom", "nom", mode="before")(_sans_espaces)
    _normaliser = field_validator("email", mode="before")(_email_normalise)

    @field_validator("email")
    @classmethod
    def _format_email(cls, valeur: str) -> str:
        if not EMAIL.match(valeur):
            raise ValueError("adresse e-mail invalide")
        return valeur


class ReponseInscriptionExpert(BaseModel):
    message: str = Field(examples=["Votre demande a été transmise au comité des risques."])
    utilisateur: UtilisateurCourant


class DemandeCompteExpert(BaseModel):
    """Une ligne de la page « Demandes de comptes experts » du comité."""
    id: str
    email: str
    prenom: str
    nom: str
    specialite: Specialite
    cree_le: datetime


class RefusCompteExpert(BaseModel):
    """Corps facultatif du refus : le motif est repris dans l'e-mail envoyé à l'expert."""
    motif: str | None = Field(default=None, max_length=500)

    _nettoyer = field_validator("motif", mode="before")(_sans_espaces)
    
class DemandeConnexion(BaseModel):
    email: str = Field(min_length=1, max_length=254)
    mot_de_passe: str = Field(min_length=1, max_length=128)

    _normaliser = field_validator("email", mode="before")(_email_normalise)


class ReponseConnexion(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(description="Durée de validité du jeton, en secondes")
    utilisateur: UtilisateurCourant