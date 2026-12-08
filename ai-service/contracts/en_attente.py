"""Format d'un document « en attente » (dépôt manuel ou veille) : ce que la piste Connaissance
produit à la fin de l'ingestion et que la piste Plateforme lit (page de validation du comité, agent
veille et impact, lettre patrimoniale).

Suit le cahier des charges §5.5 : empreinte et doublons, référence, classement, articles touchés
avec comparaison article par article, nouveaux statuts proposés pour le graphe, résumé.
Règle centrale : un document en attente n'a AUCUN effet sur la base, le graphe ou l'index tant que
le comité des risques ne l'a pas validé. `statut_propose` et `relations_proposees` sont des
propositions, écrites dans le graphe seulement après validation (CLAUDE.md règle 4, CDC §5.5).
Spécification : docs/contrats-graphe-en-attente.md. Toute modification se fait à deux.
"""
from datetime import UTC, datetime
from datetime import date as Date
from typing import Annotated, Literal, Protocol, runtime_checkable

from pydantic import BaseModel, Field, model_validator

IdDocument = Annotated[str, Field(pattern=r"^D\d{4,}$", examples=["D0001"])]
DatePartielle = Annotated[str, Field(pattern=r"^\d{4}(-\d{2}(-\d{2})?)?$", examples=["2009-02-09"])]

Origine = Literal["depot", "veille"]
Classement = Literal["nouveau_texte", "nouvelle_version", "texte_modificatif", "texte_abrogatif"]
EtatIngestion = Literal["detecte", "en_analyse", "pret_pour_validation", "echec"]
Changement = Literal["ajoute", "modifie", "abroge", "remplace"]
StatutPropose = Literal["en_vigueur", "modifie", "abroge"]
Confiance = Literal["haute", "moyenne", "faible"]
TypeRelation = Literal[
    "modifie", "abroge", "remplace", "applique", "renvoie_a",
    "exception_de", "cite", "concerne", "traduction_de",
]


class ReferenceTexte(BaseModel):
    """Identification du texte (CDC §5.5 point 2). Les valeurs de `type`, `autorite` et `domaine`
    viennent des référentiels de l'API (`GET /referentiels`)."""
    titre: str
    type: str = Field(examples=["décret"])
    numero: str | None = None
    date_texte: DatePartielle | None = None
    autorite: str = Field(examples=["Gouvernement"])
    domaine: str = Field(examples=["fiscal"])
    langue: Literal["fr", "ar", "fr/ar"]
    url_officielle: str | None = None


class Doublon(BaseModel):
    de: IdDocument
    exact: bool                                   # même SHA-256
    similarite: float = Field(ge=0.0, le=1.0)     # 1.0 si exact


class ArticleTouche(BaseModel):
    """Un article du texte rattaché qui change (CDC §5.5 point 4)."""
    document_id: IdDocument                       # texte dont l'article change
    article: str = Field(examples=["Article 12"])
    changement: Changement
    ancien_texte: str | None = None
    nouveau_texte: str | None = None
    diff: str | None = None                       # comparaison article par article (diff unifié)
    statut_propose: StatutPropose                 # PROPOSITION : écrite dans le graphe après validation
    date_effet: Date | None = None
    confiance: Confiance = "moyenne"


class RelationProposee(BaseModel):
    """Relation PROPOSÉE : elle n'entre dans le graphe qu'après validation du comité."""
    type: TypeRelation
    cible_id: IdDocument | None = None            # None si le texte cible n'est pas dans le corpus
    cible_citee: str | None = None
    articles: str | None = None
    portee: Literal["totale", "partielle"] | None = None   # seulement pour « abroge » (comme la table)
    confiance: Confiance = "moyenne"
    extrait: str | None = None                    # phrase du texte sur laquelle repose la relation

    @model_validator(mode="after")
    def _cible(self) -> "RelationProposee":
        if self.cible_id is None and not self.cible_citee:
            raise ValueError("une relation a une cible (cible_id) ou au moins un libellé")
        if self.portee is not None and self.type != "abroge":
            raise ValueError("la portée (totale ou partielle) ne concerne que « abroge »")
        return self


class DocumentEnAttente(BaseModel):
    document_id: IdDocument
    origine: Origine
    detecte_le: datetime = Field(default_factory=lambda: datetime.now(UTC))
    etat: EtatIngestion
    sha256: str = Field(min_length=64, max_length=64)
    source_url: str | None = None
    reference: ReferenceTexte
    doublon: Doublon | None = None
    classement: Classement | None = None          # vide tant que l'analyse n'est pas terminée
    texte_rattache_id: IdDocument | None = None   # texte existant visé (CDC §5.5 point 2)
    date_effet: Date | None = None
    articles_touches: list[ArticleTouche] = Field(default_factory=list)
    relations_proposees: list[RelationProposee] = Field(default_factory=list)
    resume: str = ""                              # résumé des changements présenté au comité
    erreur: str | None = None                     # renseigné si etat == « echec »

    @model_validator(mode="after")
    def _coherence(self) -> "DocumentEnAttente":
        if self.etat == "pret_pour_validation" and self.classement is None:
            raise ValueError("un document prêt pour la validation est classé")
        if self.classement not in (None, "nouveau_texte") and self.texte_rattache_id is None:
            raise ValueError("ce classement exige le texte rattaché (texte_rattache_id)")
        if self.classement == "texte_modificatif" and not self.articles_touches:
            raise ValueError("un texte modificatif liste les articles touchés")
        if self.etat == "echec" and not self.erreur:
            raise ValueError("un échec d'ingestion précise l'erreur")
        if self.doublon is not None and self.doublon.de == self.document_id:
            raise ValueError("un document n'est pas son propre doublon")
        return self


@runtime_checkable
class ServiceDocumentsEnAttente(Protocol):
    """Lecture seule pour la piste Plateforme. Aucune méthode n'écrit : la décision du comité des
    risques passe par le workflow (`ServiceWorkflow`), et seule cette décision déclenche
    l'écriture dans la base et le graphe."""

    def lister(
        self, *, origine: Origine | None = None, etat: EtatIngestion | None = None
    ) -> list[DocumentEnAttente]:
        """Du plus récemment détecté au plus ancien."""
        ...

    def lire(self, document_id: str) -> DocumentEnAttente | None:
        ...


class EnAttenteEnMemoire:
    """Bouchon : sert les documents fournis au constructeur."""

    def __init__(self, documents: list[DocumentEnAttente] | None = None) -> None:
        self._documents = {d.document_id: d for d in (documents or [])}

    def lister(
        self, *, origine: Origine | None = None, etat: EtatIngestion | None = None
    ) -> list[DocumentEnAttente]:
        retenus = [
            d for d in self._documents.values()
            if (origine is None or d.origine == origine) and (etat is None or d.etat == etat)
        ]
        retenus.sort(key=lambda d: d.detecte_le, reverse=True)
        return [d.model_copy(deep=True) for d in retenus]

    def lire(self, document_id: str) -> DocumentEnAttente | None:
        d = self._documents.get(document_id)
        return d.model_copy(deep=True) if d else None


def exemple_texte_modificatif() -> DocumentEnAttente:
    """Un texte modificatif complet, pour développer l'agent veille et impact sans attendre la
    veille réelle. Données fictives."""
    return DocumentEnAttente(
        document_id="D0099", origine="veille", etat="pret_pour_validation", sha256="a" * 64,
        reference=ReferenceTexte(
            titre="[Exemple] Circulaire modifiant l'article 12 du décret D0001",
            type="circulaire BCT", numero="2026-01", date_texte="2026-09-15",
            autorite="BCT", domaine="marché financier", langue="fr",
        ),
        classement="texte_modificatif", texte_rattache_id="D0001", date_effet=Date(2026, 10, 1),
        articles_touches=[ArticleTouche(
            document_id="D0001", article="Article 12", changement="modifie",
            ancien_texte="Le reporting est trimestriel.", nouveau_texte="Le reporting est mensuel.",
            diff="-Le reporting est trimestriel.\n+Le reporting est mensuel.",
            statut_propose="modifie", date_effet=Date(2026, 10, 1), confiance="haute",
        )],
        relations_proposees=[RelationProposee(type="modifie", cible_id="D0001", articles="art. 12",
                                              confiance="haute")],
        resume="Passe le reporting de trimestriel à mensuel (article 12).",
    )
