"""Le backend utilise les contrats et le journal d'audit de ai-service (une seule source de vérité).

Le même chemin d'import fonctionne dans les tests (pythonpath de backend/pyproject.toml) et dans
l'image Docker (contextes nommés de docker-compose.yml, copiés dans /code/contracts et /code/plateforme).
"""
from contracts.plateforme import EntreeAudit, Role, ServiceAudit, UtilisateurCourant
from plateforme.audit import AuditPostgres


def test_contrats_plateforme_importables():
    assert {r.value for r in Role} == {"collaborateur", "expert", "comite_risques"}
    utilisateur = UtilisateurCourant(
        id="U1", email="a@exemple.test", prenom="A", nom="B", role=Role.COLLABORATEUR,
        matricule="TEST-E001",
    )
    assert utilisateur.statut.value == "actif"


def test_journal_audit_importable_et_conforme_au_contrat():
    # Aucune connexion n'est ouverte à la construction : le test n'a pas besoin de base.
    audit = AuditPostgres("postgresql://inutilise")
    assert isinstance(audit, ServiceAudit)
    assert EntreeAudit(action="compte.cree").action == "compte.cree"