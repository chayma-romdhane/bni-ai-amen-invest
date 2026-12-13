from enum import Enum

from fastapi import APIRouter, Depends

from app.comptes.dependances import utilisateur_courant
from app.schemas.api import Referentiels, ValeurReferentiel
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

# Tout compte actif connecté ; l'accès est vérifié pour toutes les routes de ce routeur.
router = APIRouter(tags=["référentiels"], dependencies=[Depends(utilisateur_courant)])


def _vals(enum: type[Enum]) -> list[ValeurReferentiel]:
    # Libellé = valeur ; l'interface peut les afficher telles quelles ou les traduire.
    return [ValeurReferentiel(valeur=e.value, libelle=e.value) for e in enum]


@router.get("/referentiels", response_model=Referentiels,
            summary="Valeurs autorisées pour les filtres et les formulaires")
def lire_referentiels() -> Referentiels:
    return Referentiels(
        types=_vals(TypeDocument), autorites=_vals(Autorite),
        domaines=_vals(Domaine), langues=_vals(Langue), natures=_vals(Nature),
        statuts_juridiques=_vals(StatutJuridique),
        statuts_publication=_vals(StatutPublication),
        types_relation=_vals(TypeRelation),
    )