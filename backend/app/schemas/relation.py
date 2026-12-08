"""Relations entre textes (table `relations`, migration 005). À placer à côté de document.py."""
from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class TypeRelation(str, Enum):
    """Une arête se lit « source AGIT SUR cible »."""
    modifie = "modifie"
    abroge = "abroge"
    remplace = "remplace"
    applique = "applique"
    renvoie_a = "renvoie_a"
    exception_de = "exception_de"
    cite = "cite"
    concerne = "concerne"
    traduction_de = "traduction_de"


class Confiance(str, Enum):
    haute = "haute"
    moyenne = "moyenne"
    faible = "faible"


class Origine(str, Enum):
    texte = "texte"
    ocr = "ocr"
    nom_de_fichier = "nom_de_fichier"
    manuel = "manuel"


class Relation(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_id: str | None = Field(None, pattern=r"^D\d{4,}$", description="NULL si le texte source n'est pas dans le corpus")
    source_citee: str | None = None
    cible_id: str | None = Field(None, pattern=r"^D\d{4,}$", description="NULL si le texte cible n'est pas dans le corpus")
    cible_citee: str | None = None
    type: TypeRelation
    portee: str | None = Field(None, pattern="^(totale|partielle)$", description="Seulement pour `abroge`")
    articles: str | None = None
    confiance: Confiance
    origine: Origine
    extrait: str | None = None
    pages: str | None = None
    date_effet: date | None = Field(None, description="Date d'effet (modifie, abroge, remplace)")
    validee: bool = False
