"""Interface de recherche : `search(question, langue, date, k) -> list[PassageTrouve]`.

Appelée par les agents (juridique, fiscal, retour d'expérience, vérificateur) ; implémentée par la
piste Connaissance (recherche hybride, étape 3). D'ici là, `RechercheEnMemoire` sert de bouchon.
Spécification : docs/contrats-recherche.md. Toute modification se fait à deux (PR relue par les deux).
"""
from datetime import UTC, datetime
from datetime import date as Date
from typing import Literal, Protocol, runtime_checkable

from pydantic import BaseModel, Field, model_validator

StatutPassage = Literal["en_vigueur", "modifie", "abroge", "inconnu"]
LanguePassage = Literal["fr", "ar", "fr/ar"]
TypeCorpusPassage = Literal["juridique", "fiscal", "fiscal et juridique"]

K_MAX = 50  # même plafond que `top_k` du contrat d'API


class PassageTrouve(BaseModel):
    """Un passage renvoyé par la recherche, avec de quoi le citer et juger s'il s'applique."""
    id: str = Field(examples=["D0001-P0012"])
    document_id: str = Field(pattern=r"^D\d{4}$")
    texte: str
    reference: str = Field(examples=["Décret n° 2009-349 du 09/02/2009, art. 12"])
    article: str | None = Field(default=None, examples=["Article 12"])
    version: int = Field(default=1, ge=1)
    statut: StatutPassage
    date_debut_effet: Date | None = None
    date_fin_effet: Date | None = None
    langue: LanguePassage
    type_corpus: TypeCorpusPassage | None = None
    score: float = Field(ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _coherence(self) -> "PassageTrouve":
        if not self.id.startswith(f"{self.document_id}-"):
            raise ValueError("l'id du passage commence par l'id du document (D0001-P0012)")
        if (
            self.date_debut_effet and self.date_fin_effet
            and self.date_fin_effet <= self.date_debut_effet
        ):
            raise ValueError("date_fin_effet doit être postérieure à date_debut_effet")
        return self


class RechercheIndisponible(RuntimeError):
    """Un index ou le graphe ne répond pas. À ne jamais confondre avec « aucune source » (liste
    vide) : l'appelant signale une panne, il ne conclut pas qu'il n'existe aucun texte."""


def est_applicable(passage: PassageTrouve, a_la_date: Date) -> bool:
    """Règle d'applicabilité (migration 008). Une borne inconnue (None) n'écarte pas le passage :
    on ne perd pas un texte à cause d'une date manquante."""
    debut_ok = passage.date_debut_effet is None or passage.date_debut_effet <= a_la_date
    fin_ok = passage.date_fin_effet is None or passage.date_fin_effet > a_la_date
    return debut_ok and fin_ok


@runtime_checkable
class ServiceRecherche(Protocol):
    def search(
        self,
        question: str,
        langue: Literal["fr", "ar"] | None = None,
        date: Date | None = None,
        k: int = 10,
        *,
        type_corpus: list[TypeCorpusPassage] | None = None,
        inclure_abroges: bool = False,
    ) -> list[PassageTrouve]:
        """Renvoie au plus `k` passages, du plus au moins pertinent.

        - `langue` : langue de la question (choix de l'analyse lexicale). Ce n'est PAS un filtre :
          une question en français peut renvoyer un passage arabe (l'arabe fait foi).
        - `date` : date d'application visée ; `None` = aujourd'hui. Seuls les passages applicables
          à cette date sont renvoyés (`est_applicable`).
        - `k` : entre 1 et 50.
        - `type_corpus` : agent juridique = ["juridique", "fiscal et juridique"],
          agent fiscal = ["fiscal", "fiscal et juridique"] ; `None` = tout le corpus.
        - `inclure_abroges` : par défaut les passages au statut « abroge » sont écartés.
        - Uniquement des passages de documents `statut_publication = publie`.
        - Liste vide = aucune source trouvée (règle de la catégorie 3), pas une erreur.
        - Lève `RechercheIndisponible` si un service de recherche ne répond pas.
        """
        ...


# ---------------------------------------------------------------- Bouchon de référence


def _mots(texte: str) -> set[str]:
    return {m for m in texte.lower().replace("'", " ").split() if len(m) > 2}


class RechercheEnMemoire:
    """Recherche par recouvrement de mots sur une liste de passages fournie. Sert à tester les
    règles du contrat ; le bouchon sur le corpus pilote (21 documents) l'étend ou le remplace."""

    def __init__(self, passages: list[PassageTrouve], aujourdhui: Date | None = None) -> None:
        self._passages = list(passages)
        self._aujourdhui = aujourdhui

    def search(
        self,
        question: str,
        langue: Literal["fr", "ar"] | None = None,
        date: Date | None = None,
        k: int = 10,
        *,
        type_corpus: list[TypeCorpusPassage] | None = None,
        inclure_abroges: bool = False,
    ) -> list[PassageTrouve]:
        if not 2 <= len(question) <= 500:
            raise ValueError("la question fait entre 2 et 500 caractères")
        if not 1 <= k <= K_MAX:
            raise ValueError(f"k doit être compris entre 1 et {K_MAX}")
        visee = date or self._aujourdhui or datetime.now(UTC).date()
        mots_question = _mots(question)
        retenus: list[PassageTrouve] = []
        for p in self._passages:
            if not est_applicable(p, visee):
                continue
            if p.statut == "abroge" and not inclure_abroges:
                continue
            if type_corpus is not None and p.type_corpus not in type_corpus:
                continue
            communs = mots_question & _mots(p.texte)
            if not communs:
                continue
            retenus.append(p.model_copy(update={"score": len(communs) / len(mots_question)}))
        retenus.sort(key=lambda p: (-p.score, p.id))
        return retenus[:k]
