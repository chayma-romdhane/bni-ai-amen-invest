"""Données factices du contrat (à remplacer par la base à l'étape 1 de la Phase 1)."""
from app.schemas.api import DocumentDetail, Passage, Relation
from app.schemas.enums import (
    Autorite,
    Domaine,
    Langue,
    Nature,
    StatutJuridique,
    StatutPublication,
    TypeDocument,
    TypeRelation,
)

DOCUMENTS: list[DocumentDetail] = [
    DocumentDetail(
        id="D0001", titre="Décret n° 2009-349 du 9 février 2009",
        type=TypeDocument.DECRET, numero="2009-349", date_texte="2009-02-09",
        autorite=Autorite.GOUVERNEMENT, domaine=Domaine.INVESTISSEMENT,
        langue=Langue.FR, nature=Nature.NORMATIF,
        statut_juridique=StatutJuridique.INCONNU,
        statut_publication=StatutPublication.PUBLIE,
        url_officielle="https://www.finances.gov.tn/sites/default/files/reglementaire_fr/decret_fr_2009_349.pdf",
        pages=16, scanne=False,
        nom_stable="decret_2009-349_2009-02-09_fr.pdf",
        sha256="40fffd33d76e4754", taille_ko=200, date_collecte="2026-11-10",
        nb_passages=0, nb_relations=0,
    ),
    DocumentDetail(
        id="D0004", titre="Extrait de la loi n° 2004-61 du 27 juillet 2004",
        type=TypeDocument.LOI, numero="2004-61", date_texte="2004-07-27",
        autorite=Autorite.PARLEMENT, domaine=Domaine.INVESTISSEMENT,
        langue=Langue.FR, nature=Nature.NORMATIF,
        statut_juridique=StatutJuridique.MODIFIE,
        statut_publication=StatutPublication.EN_ATTENTE,
        pages=3, scanne=False,
        nom_stable="loi_2004-61_2004-07-27_fr.pdf",
        sha256="6cf3d6d5619fd1e1", taille_ko=61, date_collecte="2026-11-10",
        remarques="Modifiée notamment par la loi 2006-80 et la loi de finances 2007-70",
        nb_passages=1, nb_relations=1,
    ),
]

PASSAGES: list[Passage] = [
    Passage(
        id="D0004-P0001", document_id="D0004", article="Article 1er",
        hierarchie=["Titre I"], texte="(texte de l'article — exemple factice)",
        page_debut=1, langue=Langue.FR,
    ),
]

RELATIONS: list[Relation] = [
    Relation(type=TypeRelation.MODIFIE, source_id="D0004",
             cible_libelle="loi 2006-80"),
]


def trouver(doc_id: str) -> DocumentDetail | None:
    return next((d for d in DOCUMENTS if d.id == doc_id), None)
