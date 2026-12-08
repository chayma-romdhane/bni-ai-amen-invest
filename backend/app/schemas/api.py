"""Modèles de requête/réponse du contrat d'API v1 (FastAPI + Pydantic v2)."""
from datetime import date
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

from app.schemas.enums import (
    Autorite,
    Domaine,
    EtatJob,
    Langue,
    ModeRecherche,
    Nature,
    StatutJuridique,
    StatutPublication,
    TypeCorpus,  # <- ajouté (type_corpus)
    TypeDocument,
    TypeRelation,
)

T = TypeVar("T")

ID_DOCUMENT = r"^D\d{4}$"
# Date partielle : 2016, 2016-09 ou 2016-09-30 (l'inventaire contient des années seules)
DATE_PARTIELLE = r"^\d{4}(-\d{2}(-\d{2})?)?$"


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)


class ErreurAPI(BaseModel):
    code: str = Field(examples=["document_introuvable"])
    message: str
    details: dict[str, Any] | None = None


# ---------- Référentiels ----------
class ValeurReferentiel(BaseModel):
    valeur: str
    libelle: str


class Referentiels(BaseModel):
    types: list[ValeurReferentiel]
    autorites: list[ValeurReferentiel]
    domaines: list[ValeurReferentiel]
    langues: list[ValeurReferentiel]
    natures: list[ValeurReferentiel]
    statuts_juridiques: list[ValeurReferentiel]
    statuts_publication: list[ValeurReferentiel]
    types_relation: list[ValeurReferentiel]


# ---------- Documents ----------
class DocumentResume(BaseModel):
    id: str = Field(pattern=ID_DOCUMENT, examples=["D0001"])
    titre: str
    type: TypeDocument
    numero: str | None = None
    date_texte: str | None = Field(default=None, pattern=DATE_PARTIELLE)
    autorite: Autorite
    domaine: Domaine
    type_corpus: TypeCorpus | None = None  # <- ajouté (type_corpus)
    langue: Langue
    nature: Nature
    statut_juridique: StatutJuridique
    statut_publication: StatutPublication
    url_officielle: str | None = None
    pages: int | None = Field(default=None, ge=1)
    scanne: bool = False


class DocumentDetail(DocumentResume):
    nom_stable: str
    sha256: str
    taille_ko: int | None = None
    date_collecte: str | None = Field(default=None, pattern=DATE_PARTIELLE)
    remarques: str | None = None
    doublon_de: str | None = Field(default=None, pattern=ID_DOCUMENT)
    nb_passages: int = 0
    nb_relations: int = 0


class DocumentModification(BaseModel):
    """PATCH : seuls les champs fournis sont modifiés."""
    titre: str | None = None
    type: TypeDocument | None = None
    numero: str | None = None
    date_texte: str | None = Field(default=None, pattern=DATE_PARTIELLE)
    autorite: Autorite | None = None
    domaine: Domaine | None = None
    type_corpus: TypeCorpus | None = None  # <- ajouté (type_corpus)
    langue: Langue | None = None
    nature: Nature | None = None
    statut_juridique: StatutJuridique | None = None
    url_officielle: str | None = None
    remarques: str | None = None


class UploadReponse(BaseModel):
    id: str = Field(pattern=ID_DOCUMENT)
    job_id: str
    sha256: str
    statut_publication: StatutPublication = StatutPublication.EN_ATTENTE


class FichierOriginal(BaseModel):
    url: str
    expire_dans_s: int = 900


class JobStatut(BaseModel):
    job_id: str
    etat: EtatJob
    etape: str | None = Field(default=None, examples=["ocr", "decoupage", "embeddings"])
    progression: float = Field(default=0.0, ge=0.0, le=1.0)
    erreur: str | None = None


# ---------- Passages et relations ----------
class Passage(BaseModel):
    id: str = Field(examples=["D0001-P0012"])
    document_id: str = Field(pattern=ID_DOCUMENT)
    article: str | None = Field(default=None, examples=["Article 12"])
    # Clé normalisée, identique en français et en arabe : « 12 », « 12-bis » (migration 009).
    article_cle: str | None = Field(default=None, examples=["12", "12-bis"])
    hierarchie: list[str] = Field(default_factory=list, examples=[["Titre II", "Chapitre 1"]])
    texte: str
    page_debut: int | None = Field(default=None, ge=1)
    langue: Langue


class Relation(BaseModel):
    type: TypeRelation
    source_id: str = Field(pattern=ID_DOCUMENT)
    # La cible peut être hors corpus : on garde alors seulement un libellé.
    cible_id: str | None = Field(default=None, pattern=ID_DOCUMENT)
    cible_libelle: str | None = None
    precision: str | None = Field(default=None, examples=["art. 49"])
    date_effet: date | None = None  # modifie, abroge, remplace (migration 009)


class RelationsDocument(BaseModel):
    sortantes: list[Relation]
    entrantes: list[Relation]


# ---------- Recherche ----------
class FiltresRecherche(BaseModel):
    type: TypeDocument | None = None
    autorite: Autorite | None = None
    domaine: Domaine | None = None
    # Agent juridique : ["juridique", "fiscal et juridique"] ; agent fiscal : ["fiscal", "fiscal et juridique"]
    type_corpus: list[TypeCorpus] | None = None  # <- ajouté (type_corpus)
    langue: Langue | None = None
    statut_juridique: StatutJuridique | None = None


class RechercheRequete(BaseModel):
    requete: str = Field(min_length=2, max_length=500)
    mode: ModeRecherche = ModeRecherche.HYBRIDE
    top_k: int = Field(default=10, ge=1, le=50)
    filtres: FiltresRecherche = Field(default_factory=FiltresRecherche)
    inclure_abroges: bool = False


class ResultatRecherche(BaseModel):
    passage: Passage
    score: float
    reference: str = Field(examples=["Décret n° 2009-349 du 09/02/2009, art. 12"])
    statut_juridique: StatutJuridique


class RechercheReponse(BaseModel):
    resultats: list[ResultatRecherche]
    total: int
    duree_ms: int


# ---------- Questions ----------
class QuestionRequete(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    langue: Langue | None = None
    conversation_id: str | None = None


class Citation(BaseModel):
    document_id: str = Field(pattern=ID_DOCUMENT)
    passage_id: str
    reference: str
    extrait: str
    statut_juridique: StatutJuridique


class QuestionReponse(BaseModel):
    reponse: str
    citations: list[Citation]
    agents: list[str] = Field(default_factory=list, examples=[["juridique"]])
    langue: Langue
    necessite_validation: bool = False