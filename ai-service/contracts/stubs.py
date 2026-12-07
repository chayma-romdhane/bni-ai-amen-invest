"""Bouchons (stubs) de la piste Chayma, pour que la piste Yassmine teste le dépôt de documents et la
veille sans attendre les cartes 1.2 (comptes), 1.3 (audit) et la Phase 5 (workflow).

Tout est en mémoire et perdu à l'arrêt. L'intégration se fait en remplaçant ces objets par les vrais
services : ils respectent les mêmes Protocol (`ServiceAudit`, `ServiceWorkflow`).
"""
from datetime import UTC, datetime

from contracts.plateforme import (
    ETATS_OUVERTS,
    DemandeValidation,
    EntreeAudit,
    EtatValidation,
    Role,
    ServiceAudit,
    SoumissionInvalide,
    Specialite,
    TypeObjet,
    UtilisateurCourant,
)


def utilisateur_factice(
    role: Role = Role.COLLABORATEUR, specialite: Specialite | None = None
) -> UtilisateurCourant:
    """Utilisateur connecté de test. Un expert reçoit la spécialité juridique par défaut."""
    if role is Role.EXPERT:
        return UtilisateurCourant(
            id="U-EXPERT", email="expert@test.local", prenom="Eya", nom="Expert",
            role=role, specialite=specialite or Specialite.JURIDIQUE,
        )
    return UtilisateurCourant(
        id=f"U-{role.value.upper()}", email=f"{role.value}@test.local", prenom="Test",
        nom=role.value.capitalize(), role=role, matricule="M0001",
    )


class AuditEnMemoire:
    """Journal en ajout seul : pas de méthode pour modifier ou supprimer une entrée."""

    def __init__(self) -> None:
        self._entrees: list[EntreeAudit] = []

    def enregistrer(self, entree: EntreeAudit) -> int:
        self._entrees.append(entree.model_copy(deep=True))
        return len(self._entrees)

    def lister(
        self, *, acteur_id: str | None = None, action: str | None = None, limite: int = 50
    ) -> list[EntreeAudit]:
        retenues = [
            e for e in reversed(self._entrees)
            if (acteur_id is None or e.acteur_id == acteur_id)
            and (action is None or e.action == action)
        ]
        return [e.model_copy(deep=True) for e in retenues[:limite]]


class WorkflowEnMemoire:
    """Applique les règles de `soumettre` décrites dans docs/contrats-plateforme.md §4."""

    def __init__(self, audit: ServiceAudit | None = None) -> None:
        self._audit = audit if audit is not None else AuditEnMemoire()
        self._demandes: dict[str, DemandeValidation] = {}

    def soumettre(
        self,
        type_objet: TypeObjet,
        objet_id: str,
        demandeur: UtilisateurCourant | None,
        *,
        expert_id: str | None = None,
        resume: str = "",
    ) -> DemandeValidation:
        if type_objet is TypeObjet.DOCUMENT:
            if expert_id is not None:
                raise SoumissionInvalide("un document est validé par le comité, sans expert")
            etat = EtatValidation.EN_ATTENTE_COMITE
        else:
            if demandeur is None or demandeur.role is not Role.COLLABORATEUR:
                raise SoumissionInvalide("une réponse est soumise par un collaborateur")
            if not expert_id:
                raise SoumissionInvalide("le collaborateur choisit l'expert (expert_id)")
            etat = EtatValidation.EN_ATTENTE_EXPERT

        if any(
            d.type_objet is type_objet and d.objet_id == objet_id and d.etat in ETATS_OUVERTS
            for d in self._demandes.values()
        ):
            raise SoumissionInvalide(f"une demande est déjà ouverte pour {objet_id}")

        maintenant = datetime.now(UTC)
        demande = DemandeValidation(
            id=f"V{len(self._demandes) + 1:04d}", type_objet=type_objet, objet_id=objet_id,
            demandeur_id=demandeur.id if demandeur else None, expert_id=expert_id, etat=etat,
            resume=resume, cree_le=maintenant, mis_a_jour_le=maintenant,
        )
        self._demandes[demande.id] = demande
        self._audit.enregistrer(EntreeAudit(
            acteur_id=demande.demandeur_id,
            acteur_role=demandeur.role if demandeur else None,
            action="validation.soumise", objet_type=type_objet.value, objet_id=objet_id,
            details={"demande_id": demande.id, "etat": etat.value},
        ))
        return demande.model_copy(deep=True)

    def lire(self, demande_id: str) -> DemandeValidation | None:
        demande = self._demandes.get(demande_id)
        return demande.model_copy(deep=True) if demande else None
