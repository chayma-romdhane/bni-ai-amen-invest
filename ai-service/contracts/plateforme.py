"""Contrat « plateforme » : ce que la piste Chayma (API, comptes, workflow) offre à la piste
Yassmine (corpus, ingestion, recherche, veille).

Uniquement des types Pydantic et des Protocol : aucune dépendance à FastAPI, PostgreSQL ou Redis.
Les vraies implémentations arrivent avec les cartes 1.2 (comptes), 1.3 (audit) et la Phase 5
(workflow) ; d'ici là, `contracts.stubs` fournit des versions en mémoire.

Spécification complète : docs/contrats-plateforme.md.
Toute modification de ce fichier se fait à deux (PR relue par les deux).
"""
from datetime import UTC, datetime
from enum import Enum
from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field, model_validator

# ---------------------------------------------------------------- Rôles, comptes, jeton


class Role(str, Enum):
    """Les 3 profils du cahier des charges (§8.2)."""
    COLLABORATEUR = "collaborateur"
    EXPERT = "expert"
    COMITE_RISQUES = "comite_risques"


class Specialite(str, Enum):
    JURIDIQUE = "juridique"
    FISCALE = "fiscale"


class StatutCompte(str, Enum):
    ACTIF = "actif"
    EN_ATTENTE = "en_attente"  # expert dont la demande n'est pas encore traitée : connexion refusée
    INACTIF = "inactif"


class UtilisateurCourant(BaseModel):
    """L'utilisateur connecté, tel que le voient les services (extrait du jeton)."""
    id: str
    email: str
    prenom: str
    nom: str
    role: Role
    specialite: Specialite | None = None   # uniquement pour un expert
    matricule: str | None = None           # uniquement pour un employé (collaborateur, comité)
    statut: StatutCompte = StatutCompte.ACTIF

    @model_validator(mode="after")
    def _coherence_role(self) -> "UtilisateurCourant":
        if self.role is Role.EXPERT:
            if self.specialite is None:
                raise ValueError("un expert a une spécialité (juridique ou fiscale)")
            if self.matricule is not None:
                raise ValueError("un expert n'a pas de matricule")
        else:
            if self.specialite is not None:
                raise ValueError("seul un expert a une spécialité")
            if not self.matricule:
                raise ValueError("un employé a un matricule")
        return self


class JetonClaims(BaseModel):
    """Contenu du jeton d'accès (JWT signé). Dates en secondes depuis 1970 (UTC)."""
    sub: str                                # id de l'utilisateur
    role: Role
    specialite: Specialite | None = None
    iat: int
    exp: int

    @model_validator(mode="after")
    def _expiration(self) -> "JetonClaims":
        if self.exp <= self.iat:
            raise ValueError("exp doit être postérieur à iat")
        return self


# ---------------------------------------------------------------- Journal d'audit


class EntreeAudit(BaseModel):
    """Une ligne du journal d'audit. Le journal est en ajout seul : jamais de UPDATE ni de DELETE."""
    horodatage: datetime = Field(default_factory=lambda: datetime.now(UTC))
    acteur_id: str | None = None            # None : action du système (veille, tâche planifiée)
    acteur_role: Role | None = None
    # « domaine.verbe » en minuscules, ex. compte.valide, validation.soumise, agent.execution
    action: str = Field(pattern=r"^[a-z_]+\.[a-z_]+$")
    objet_type: str | None = None           # ex. « document », « reponse », « compte »
    objet_id: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)


@runtime_checkable
class ServiceAudit(Protocol):
    """Volontairement sans méthode de modification ni de suppression."""

    def enregistrer(self, entree: EntreeAudit) -> int:
        """Ajoute une entrée et renvoie son numéro (croissant, jamais réutilisé)."""
        ...

    def lister(
        self, *, acteur_id: str | None = None, action: str | None = None, limite: int = 50
    ) -> list[EntreeAudit]:
        """Entrées les plus récentes d'abord."""
        ...


# ---------------------------------------------------------------- Workflow de validation


class TypeObjet(str, Enum):
    REPONSE = "reponse"    # réponse de catégorie 2 ou 3 : expert, puis comité (CDC §5.4)
    DOCUMENT = "document"  # texte « en attente » (dépôt ou veille) : comité seul (CDC §5.5)


class EtatValidation(str, Enum):
    BROUILLON = "brouillon"                    # préparé, pas encore soumis
    EN_ATTENTE_EXPERT = "en_attente_expert"    # réponse dans la file de l'expert choisi
    EN_ATTENTE_COMITE = "en_attente_comite"    # en attente du comité des risques
    VALIDEE = "validee"
    REFUSEE = "refusee"


ETATS_OUVERTS = frozenset(
    {EtatValidation.BROUILLON, EtatValidation.EN_ATTENTE_EXPERT, EtatValidation.EN_ATTENTE_COMITE}
)


class DemandeValidation(BaseModel):
    id: str = Field(examples=["V0001"])
    type_objet: TypeObjet
    objet_id: str                           # « D0123 » pour un document, id de la réponse sinon
    demandeur_id: str | None = None         # None : soumission automatique (veille)
    expert_id: str | None = None            # renseigné pour une réponse, absent pour un document
    etat: EtatValidation
    resume: str = ""
    motif_refus: str | None = None
    cree_le: datetime
    mis_a_jour_le: datetime


class SoumissionInvalide(ValueError):
    """La soumission viole une règle du workflow (voir docs/contrats-plateforme.md §4)."""


@runtime_checkable
class ServiceWorkflow(Protocol):
    """Partie du workflow que la piste Yassmine appelle. Les transitions suivantes (réponse de
    l'expert, décision du comité) restent internes à la piste Chayma."""

    def soumettre(
        self,
        type_objet: TypeObjet,
        objet_id: str,
        demandeur: UtilisateurCourant | None,
        *,
        expert_id: str | None = None,
        resume: str = "",
    ) -> DemandeValidation:
        """Crée une demande de validation.

        - document : `expert_id` absent ; état initial `en_attente_comite` ; `demandeur` peut
          être None (veille automatique).
        - réponse : `demandeur` collaborateur et `expert_id` obligatoires ; état initial
          `en_attente_expert`.
        - lève `SoumissionInvalide` si une demande ouverte existe déjà pour cet objet.
        """
        ...

    def lire(self, demande_id: str) -> DemandeValidation | None:
        ...
