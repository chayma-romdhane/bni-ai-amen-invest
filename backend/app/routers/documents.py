import hashlib
import uuid
from typing import Annotated

from contracts.plateforme import Role, UtilisateurCourant
from fastapi import APIRouter, Depends, File, Path, Query, UploadFile

from app.comptes.dependances import comite_requis, utilisateur_courant
from app.errors import ErreurMetier
from app.routers import demo
from app.schemas.api import (
    ID_DOCUMENT,
    DocumentDetail,
    DocumentModification,
    DocumentResume,
    ErreurAPI,
    FichierOriginal,
    Page,
    Passage,
    RelationsDocument,
    UploadReponse,
)
from app.schemas.enums import (
    Autorite,
    Domaine,
    Langue,
    Nature,
    StatutJuridique,
    StatutPublication,
    TypeDocument,
)

router = APIRouter(prefix="/documents", tags=["documents"])

DocId = Path(pattern=ID_DOCUMENT, description="Identifiant stable, ex. D0001")
INTROUVABLE = {404: {"model": ErreurAPI, "description": "Document introuvable"}}

# Lecture : tout compte actif. Écriture (dépôt, métadonnées, publication) : comité seulement.
Lecteur = Annotated[UtilisateurCourant, Depends(utilisateur_courant)]
Comite = Annotated[UtilisateurCourant, Depends(comite_requis)]


def _voit_les_en_attente(utilisateur: UtilisateurCourant) -> bool:
    """Règle 4 de CLAUDE.md : seul le comité voit les documents pas encore validés."""
    return utilisateur.role is Role.COMITE_RISQUES


def _doc_ou_404(doc_id: str, utilisateur: UtilisateurCourant) -> DocumentDetail:
    """Un document `en_attente` est « introuvable » pour qui n'est pas du comité : on ne révèle pas
    qu'il existe."""
    doc = demo.trouver(doc_id)
    if doc is None or (
        doc.statut_publication != StatutPublication.PUBLIE
        and not _voit_les_en_attente(utilisateur)
    ):
        raise ErreurMetier(404, "document_introuvable", f"Le document {doc_id} n'existe pas.")
    return doc


@router.get("", response_model=Page[DocumentResume], summary="Lister les documents")
def lister_documents(
    utilisateur: Lecteur,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = Query(None, description="Recherche dans le titre et le numéro"),
    type: TypeDocument | None = None,
    autorite: Autorite | None = None,
    domaine: Domaine | None = None,
    langue: Langue | None = None,
    nature: Nature | None = None,
    statut_juridique: StatutJuridique | None = None,
    statut_publication: StatutPublication | None = None,
) -> Page[DocumentResume]:
    docs = list(demo.DOCUMENTS)
    if not _voit_les_en_attente(utilisateur):
        # Filtre imposé par le serveur : un `statut_publication=en_attente` demandé par un
        # collaborateur ou un expert ne renvoie donc rien.
        docs = [d for d in docs if d.statut_publication == StatutPublication.PUBLIE]
    if q:
        q_min = q.lower()
        docs = [d for d in docs if q_min in d.titre.lower() or q_min in (d.numero or "").lower()]
    for champ, valeur in [("type", type), ("autorite", autorite), ("domaine", domaine),
                          ("langue", langue), ("nature", nature),
                          ("statut_juridique", statut_juridique),
                          ("statut_publication", statut_publication)]:
        if valeur is not None:
            docs = [d for d in docs if getattr(d, champ) == valeur]
    debut = (page - 1) * page_size
    items = [DocumentResume(**d.model_dump()) for d in docs[debut:debut + page_size]]
    return Page[DocumentResume](items=items, total=len(docs), page=page, page_size=page_size)


@router.post("", response_model=UploadReponse, status_code=202,
             summary="Téléverser un document (traitement asynchrone)",
             responses={409: {"model": ErreurAPI, "description": "SHA-256 déjà connu"}})
async def televerser_document(
    file: Annotated[UploadFile, File()], utilisateur: Comite
) -> UploadReponse:
    sha = hashlib.sha256()
    while bloc := await file.read(1024 * 1024):
        sha.update(bloc)
    empreinte = sha.hexdigest()
    # TODO (Phase 1, étape 1) : vérifier le doublon en base, stocker dans MinIO, créer la ligne.
    return UploadReponse(id="D0374", job_id=str(uuid.uuid4()), sha256=empreinte)


@router.get("/{doc_id}", response_model=DocumentDetail, responses=INTROUVABLE,
            summary="Détail d'un document")
def lire_document(utilisateur: Lecteur, doc_id: str = DocId) -> DocumentDetail:
    return _doc_ou_404(doc_id, utilisateur)


@router.patch("/{doc_id}", response_model=DocumentDetail, responses=INTROUVABLE,
              summary="Corriger les métadonnées")
def modifier_document(
    modif: DocumentModification, utilisateur: Comite, doc_id: str = DocId
) -> DocumentDetail:
    doc = _doc_ou_404(doc_id, utilisateur)
    return doc.model_copy(update=modif.model_dump(exclude_unset=True))


@router.post("/{doc_id}/publication", response_model=DocumentDetail,
             responses={**INTROUVABLE,
                        409: {"model": ErreurAPI, "description": "Déjà publié"}},
             summary="Publier un document en attente")
def publier_document(utilisateur: Comite, doc_id: str = DocId) -> DocumentDetail:
    doc = _doc_ou_404(doc_id, utilisateur)
    if doc.statut_publication == StatutPublication.PUBLIE:
        raise ErreurMetier(409, "deja_publie", f"Le document {doc_id} est déjà publié.")
    return doc.model_copy(update={"statut_publication": StatutPublication.PUBLIE})


@router.get("/{doc_id}/fichier", response_model=FichierOriginal, responses=INTROUVABLE,
            summary="URL temporaire vers le fichier original (MinIO)")
def lire_fichier(utilisateur: Lecteur, doc_id: str = DocId) -> FichierOriginal:
    _doc_ou_404(doc_id, utilisateur)
    return FichierOriginal(url=f"http://localhost:9000/amen-invest/{doc_id}.pdf?signature=TODO")


@router.get("/{doc_id}/passages", response_model=Page[Passage], responses=INTROUVABLE,
            summary="Articles du document, avec hiérarchie")
def lister_passages(utilisateur: Lecteur, doc_id: str = DocId, page: int = Query(1, ge=1),
                    page_size: int = Query(50, ge=1, le=100)) -> Page[Passage]:
    _doc_ou_404(doc_id, utilisateur)
    items = [p for p in demo.PASSAGES if p.document_id == doc_id]
    debut = (page - 1) * page_size
    return Page[Passage](items=items[debut:debut + page_size], total=len(items),
                         page=page, page_size=page_size)


@router.get("/{doc_id}/relations", response_model=RelationsDocument, responses=INTROUVABLE,
            summary="Relations entrantes et sortantes (9 types)")
def lister_relations(utilisateur: Lecteur, doc_id: str = DocId) -> RelationsDocument:
    _doc_ou_404(doc_id, utilisateur)
    return RelationsDocument(
        sortantes=[r for r in demo.RELATIONS if r.source_id == doc_id],
        entrantes=[r for r in demo.RELATIONS if r.cible_id == doc_id],
    )