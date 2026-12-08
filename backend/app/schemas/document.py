# backend/app/schemas/document.py
from datetime import date
from enum import Enum

from pydantic import BaseModel, Field, HttpUrl


class Statut(str, Enum):
    en_vigueur = "en_vigueur"
    modifie = "modifie"
    abroge = "abroge"
    inconnu = "inconnu"


class Langue(str, Enum):
    fr = "fr"
    ar = "ar"
    fr_ar = "fr/ar"


class Document(BaseModel):
    id: str                                   # ex. "doc_0001"
    titre: str
    type: str | None = None
    numero: str | None = None                 # ex. "Loi n° 2009-64"
    date_publication: date | None = None
    autorite: str | None = None               # CMF, Ministère des Finances, JORT...
    domaine: str                              # fiscalite, juridique, marche_financier...
    langue: Langue
    statut: Statut
    url_origine: HttpUrl | None = None
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    chemin_fichier: str


class Passage(BaseModel):
    id: str
    document_id: str
    ordre: int
    page: int | None = None
    article: str | None = None                # ex. "Article 12"
    article_cle: str | None = None            # ex. "12", "12-bis" (migration 009)
    texte: str