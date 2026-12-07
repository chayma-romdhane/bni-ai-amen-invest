"""Messages échangés sur le WebSocket des questions (serveur → interface).

Chaque message est un objet JSON avec un champ `type`. Ordre d'une réponse normale :
    etape* → sources → texte* → score → fin        (ou `erreur` à tout moment, qui termine le flux)

Voir docs/contrats-plateforme.md §5. Toute modification se fait à deux (PR relue par les deux).
"""
from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter

StatutJuridiqueTexte = Literal["en_vigueur", "modifie", "abroge", "inconnu"]
Etape = Literal["classification", "recherche", "analyse", "verification", "redaction"]
RegleBloquante = Literal["texte_abroge_cite", "aucune_source", "sujet_sensible"]


class SourceCitee(BaseModel):
    """Passage cité à l'appui de la réponse (même contenu que `Citation` du contrat d'API)."""
    document_id: str = Field(pattern=r"^D\d{4}$")
    passage_id: str = Field(examples=["D0001-P0012"])
    reference: str = Field(examples=["Décret n° 2009-349 du 09/02/2009, art. 12"])
    extrait: str
    statut_juridique: StatutJuridiqueTexte
    version: int | None = Field(default=None, ge=1)


class MessageEtape(BaseModel):
    type: Literal["etape"] = "etape"
    etape: Etape
    libelle: str | None = None


class MessageSources(BaseModel):
    type: Literal["sources"] = "sources"
    sources: list[SourceCitee]


class MessageTexte(BaseModel):
    """Fragment de la réponse, à concaténer dans l'ordre de réception."""
    type: Literal["texte"] = "texte"
    delta: str


class MessageScore(BaseModel):
    type: Literal["score"] = "score"
    score: float = Field(ge=0.0, le=1.0)
    categorie: Literal[1, 2, 3]
    necessite_validation: bool
    regles_appliquees: list[RegleBloquante] = Field(default_factory=list)


class MessageFin(BaseModel):
    type: Literal["fin"] = "fin"
    reponse_id: str
    langue: Literal["fr", "ar"]


class MessageErreur(BaseModel):
    type: Literal["erreur"] = "erreur"
    code: str = Field(examples=["service_indisponible"])
    message: str


MessageWS = Annotated[
    MessageEtape | MessageSources | MessageTexte | MessageScore | MessageFin | MessageErreur,
    Field(discriminator="type"),
]

_ADAPTATEUR: TypeAdapter[MessageWS] = TypeAdapter(MessageWS)


def lire_message(brut: str | bytes) -> MessageWS:
    """Décode un message JSON reçu ; lève `pydantic.ValidationError` s'il est invalide."""
    return _ADAPTATEUR.validate_json(brut)


def ecrire_message(message: MessageWS) -> str:
    """Encode un message en JSON (champs absents omis)."""
    return _ADAPTATEUR.dump_json(message, exclude_none=True).decode()
