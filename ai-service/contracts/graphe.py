"""Interface du graphe normatif : les 5 requêtes prédéfinies (pas de text-to-Cypher).

Appelée par les agents (juridique, fiscal, veille et impact, vérificateur) ; implémentée par la piste
Connaissance au-dessus de Neo4j. D'ici là, `GrapheEnMemoire` sert de bouchon et de test de référence.
Spécification : docs/contrats-graphe-en-attente.md. Toute modification se fait à deux (PR relue
par les deux).
"""
import re
from collections import deque
from datetime import UTC, datetime
from datetime import date as Date
from typing import Annotated, Literal, Protocol, runtime_checkable

from pydantic import BaseModel, Field, model_validator

IdDocument = Annotated[str, Field(pattern=r"^D\d{4,}$", examples=["D0001"])]
StatutJuridique = Literal["en_vigueur", "modifie", "abroge", "inconnu"]
TypeRelation = Literal[
    "modifie", "abroge", "remplace", "applique", "renvoie_a",
    "exception_de", "cite", "concerne", "traduction_de",
]
TypeModification = Literal["modifie", "abroge", "remplace"]
Portee = Literal["totale", "partielle"]
PROFONDEUR_MAX = 3


class VersionArticle(BaseModel):
    version: int = Field(ge=1)
    date_debut_effet: Date | None = None
    date_fin_effet: Date | None = None
    statut: StatutJuridique
    modifie_par: IdDocument | None = None   # texte qui a créé cette version (None : version initiale)
    passage_id: str | None = Field(default=None, examples=["D0001-P0012"])

    @model_validator(mode="after")
    def _periode(self) -> "VersionArticle":
        if (
            self.date_debut_effet and self.date_fin_effet
            and self.date_fin_effet <= self.date_debut_effet
        ):
            raise ValueError("date_fin_effet doit être postérieure à date_debut_effet")
        return self


class StatutArticle(BaseModel):
    document_id: IdDocument
    article: str = Field(examples=["Article 12"])
    a_la_date: Date
    statut: StatutJuridique
    version: int | None = Field(default=None, ge=1)   # None si le statut est « inconnu »
    date_debut_effet: Date | None = None
    date_fin_effet: Date | None = None
    modifie_par: IdDocument | None = None


class TexteLie(BaseModel):
    document_id: IdDocument
    relation: TypeRelation
    sens: Literal["sortante", "entrante"]   # vu depuis le texte d'où l'on part à ce saut
    articles: str | None = None
    portee: Portee | None = None
    profondeur: int = Field(default=1, ge=1, le=PROFONDEUR_MAX)


class TexteModificateur(BaseModel):
    document_id: IdDocument
    type: TypeModification
    date_effet: Date | None = None
    articles: str | None = None             # None : agit sur le texte entier
    portee: Portee | None = None


class TraductionTexte(BaseModel):
    document_id: IdDocument                 # le texte jumeau
    langue: Literal["fr", "ar"]


class GrapheIndisponible(RuntimeError):
    """Neo4j ne répond pas. À ne pas confondre avec « aucun résultat » (liste vide, statut inconnu)."""


@runtime_checkable
class ServiceGraphe(Protocol):
    def statut_article(
        self, document_id: str, article: str, a_la_date: Date | None = None
    ) -> StatutArticle:
        """Statut et version d'un article à une date (`None` = aujourd'hui). Article ou texte
        absent du graphe, ou date antérieure à la première version : statut « inconnu »."""
        ...

    def versions(self, document_id: str, article: str) -> list[VersionArticle]:
        """Toutes les versions de l'article, de la plus ancienne à la plus récente."""
        ...

    def textes_lies(
        self,
        document_id: str,
        *,
        types: list[TypeRelation] | None = None,
        profondeur: int = 1,
        seulement_validees: bool = True,
    ) -> list[TexteLie]:
        """Textes reliés, dans les deux sens, sans doublon ni le texte de départ. `profondeur`
        de 1 à 3. Seuls les documents publiés sont renvoyés. Triés par profondeur, type puis id."""
        ...

    def textes_modificateurs(
        self, document_id: str, article: str | None = None
    ) -> list[TexteModificateur]:
        """Textes qui modifient, abrogent ou remplacent ce texte (ou cet article), triés par date
        d'effet croissante (date inconnue en dernier). Relations validées uniquement."""
        ...

    def traduction(self, document_id: str) -> TraductionTexte | None:
        """Version dans l'autre langue (relation traduction_de), ou None."""
        ...


# ---------------------------------------------------------------- Bouchon de référence


class Arete(BaseModel):
    """Une relation entre deux textes : « source AGIT SUR cible » (comme la table `relations`)."""
    source_id: IdDocument
    cible_id: IdDocument
    type: TypeRelation
    articles: str | None = None
    portee: Portee | None = None
    date_effet: Date | None = None
    validee: bool = True

    @model_validator(mode="after")
    def _portee(self) -> "Arete":
        if self.portee is not None and self.type != "abroge":
            raise ValueError("la portée ne concerne que « abroge » (comme la table relations)")
        return self


_CHIFFRES_ARABES = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
_SUFFIXES = {"bis": "bis", "ter": "ter", "quater": "quater", "مكرر": "bis",
             "مكرر ثلاثا": "ter", "مكرر رابعا": "quater"}
_MOTIF_ARTICLE = re.compile(
    r"(\d+)(?:\s*-?\s*(مكرر\s+ثلاثا|مكرر\s+رابعا|مكرر|bis|ter|quater))?", re.IGNORECASE
)


def cles_articles(libelle: str | None) -> list[str]:
    """Clés normalisées des articles d'un libellé, dans l'ordre. Même clé en français et en arabe :
    « Article 12 » et « الفصل 12 » → « 12 » ; « art. 12 bis » et « الفصل 12 مكرر » → « 12-bis » ;
    « art. 12 et 14 » → « 12 », « 14 ». Les intervalles (« 12 à 14 ») ne sont pas développés."""
    texte = (libelle or "").translate(_CHIFFRES_ARABES)
    cles = []
    for nombre, suffixe in _MOTIF_ARTICLE.findall(texte):
        suffixe = _SUFFIXES.get(" ".join(suffixe.lower().split()), "") if suffixe else ""
        cles.append(f"{int(nombre)}-{suffixe}" if suffixe else str(int(nombre)))
    return cles


def cle_article(libelle: str | None) -> str | None:
    """Clé du premier article du libellé, ou None."""
    cles = cles_articles(libelle)
    return cles[0] if cles else None


class GrapheEnMemoire:
    def __init__(
        self,
        versions: dict[tuple[str, str], list[VersionArticle]] | None = None,
        aretes: list[Arete] | None = None,
        langues: dict[str, Literal["fr", "ar"]] | None = None,
        aujourdhui: Date | None = None,
    ) -> None:
        self._versions = {(d, cle_article(a) or a): v for (d, a), v in (versions or {}).items()}
        self._aretes = aretes or []
        self._langues = langues or {}
        self._aujourdhui = aujourdhui

    def _date(self, d: Date | None) -> Date:
        return d or self._aujourdhui or datetime.now(UTC).date()

    def versions(self, document_id: str, article: str) -> list[VersionArticle]:
        return sorted(
            self._versions.get((document_id, cle_article(article) or article), []),
            key=lambda v: v.version,
        )

    def statut_article(
        self, document_id: str, article: str, a_la_date: Date | None = None
    ) -> StatutArticle:
        d = self._date(a_la_date)
        applicables = [
            v for v in self.versions(document_id, article)
            if (v.date_debut_effet is None or v.date_debut_effet <= d)
            and (v.date_fin_effet is None or v.date_fin_effet > d)
        ]
        if not applicables:
            return StatutArticle(document_id=document_id, article=article, a_la_date=d,
                                 statut="inconnu")
        v = applicables[-1]
        return StatutArticle(
            document_id=document_id, article=article, a_la_date=d, statut=v.statut,
            version=v.version, date_debut_effet=v.date_debut_effet,
            date_fin_effet=v.date_fin_effet, modifie_par=v.modifie_par,
        )

    def _voisins(self, document_id, types, seulement_validees):
        for a in self._aretes:
            if seulement_validees and not a.validee:
                continue
            if types is not None and a.type not in types:
                continue
            if a.source_id == document_id:
                yield a, a.cible_id, "sortante"
            elif a.cible_id == document_id:
                yield a, a.source_id, "entrante"

    def textes_lies(
        self,
        document_id: str,
        *,
        types: list[TypeRelation] | None = None,
        profondeur: int = 1,
        seulement_validees: bool = True,
    ) -> list[TexteLie]:
        if not 1 <= profondeur <= PROFONDEUR_MAX:
            raise ValueError(f"profondeur comprise entre 1 et {PROFONDEUR_MAX}")
        vus = {document_id}
        trouves: list[TexteLie] = []
        file = deque([(document_id, 1)])
        while file:
            courant, niveau = file.popleft()
            for a, autre, sens in self._voisins(courant, types, seulement_validees):
                if autre in vus:
                    continue
                vus.add(autre)
                trouves.append(TexteLie(document_id=autre, relation=a.type, sens=sens,
                                        articles=a.articles, portee=a.portee, profondeur=niveau))
                if niveau < profondeur:
                    file.append((autre, niveau + 1))
        return sorted(trouves, key=lambda t: (t.profondeur, t.relation, t.document_id))

    def textes_modificateurs(
        self, document_id: str, article: str | None = None
    ) -> list[TexteModificateur]:
        voulus = set(cles_articles(article))
        resultat = []
        for a in self._aretes:
            if a.cible_id != document_id or not a.validee:
                continue
            if a.type not in ("modifie", "abroge", "remplace"):
                continue
            if voulus and a.articles is not None and not (voulus & set(cles_articles(a.articles))):
                continue
            resultat.append(TexteModificateur(
                document_id=a.source_id, type=a.type, date_effet=a.date_effet,
                articles=a.articles, portee=a.portee,
            ))
        return sorted(resultat, key=lambda t: (t.date_effet is None, t.date_effet or Date.min,
                                               t.document_id))

    def traduction(self, document_id: str) -> TraductionTexte | None:
        for a, autre, _ in self._voisins(document_id, ["traduction_de"], True):
            langue = self._langues.get(autre)
            if langue is not None:
                return TraductionTexte(document_id=autre, langue=langue)
        return None
