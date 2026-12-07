import json

import pytest
from pydantic import ValidationError

from contracts.messages_ws import (
    MessageEtape,
    MessageFin,
    MessageScore,
    MessageSources,
    MessageTexte,
    SourceCitee,
    ecrire_message,
    lire_message,
)
from contracts.plateforme import (
    EntreeAudit,
    EtatValidation,
    JetonClaims,
    Role,
    ServiceAudit,
    ServiceWorkflow,
    SoumissionInvalide,
    Specialite,
    TypeObjet,
    UtilisateurCourant,
)
from contracts.stubs import AuditEnMemoire, WorkflowEnMemoire, utilisateur_factice


# ---------- Utilisateur et jeton
def test_utilisateur_factice_pour_chaque_role():
    for role in Role:
        u = utilisateur_factice(role)
        assert u.role is role
        assert (u.specialite is not None) == (role is Role.EXPERT)
        assert (u.matricule is not None) == (role is not Role.EXPERT)


def test_expert_sans_specialite_refuse():
    with pytest.raises(ValidationError):
        UtilisateurCourant(id="1", email="a@b.c", prenom="A", nom="B", role=Role.EXPERT)


def test_employe_sans_matricule_refuse():
    with pytest.raises(ValidationError):
        UtilisateurCourant(id="1", email="a@b.c", prenom="A", nom="B", role=Role.COLLABORATEUR)


def test_collaborateur_avec_specialite_refuse():
    with pytest.raises(ValidationError):
        UtilisateurCourant(
            id="1", email="a@b.c", prenom="A", nom="B", role=Role.COMITE_RISQUES,
            matricule="M1", specialite=Specialite.FISCALE,
        )


def test_jeton_expire_apres_emission():
    JetonClaims(sub="1", role=Role.COLLABORATEUR, iat=100, exp=200)
    with pytest.raises(ValidationError):
        JetonClaims(sub="1", role=Role.COLLABORATEUR, iat=200, exp=200)


# ---------- Audit
def test_audit_respecte_le_protocol_et_n_expose_aucune_modification():
    audit = AuditEnMemoire()
    assert isinstance(audit, ServiceAudit)
    publiques = {n for n in dir(audit) if not n.startswith("_")}
    assert publiques == {"enregistrer", "lister"}


def test_audit_ajout_seul_et_copies():
    audit = AuditEnMemoire()
    n1 = audit.enregistrer(EntreeAudit(action="compte.cree", acteur_id="U1"))
    n2 = audit.enregistrer(EntreeAudit(action="document.depose", acteur_id="U2"))
    assert (n1, n2) == (1, 2)
    liste = audit.lister()
    assert [e.action for e in liste] == ["document.depose", "compte.cree"]  # récentes d'abord
    liste[0].action = "x.y"  # modifier la copie ne change pas le journal
    assert audit.lister()[0].action == "document.depose"
    assert [e.acteur_id for e in audit.lister(acteur_id="U1")] == ["U1"]
    assert len(audit.lister(limite=1)) == 1


@pytest.mark.parametrize("action", ["Compte.cree", "compte", "compte.cree.encore", ""])
def test_action_d_audit_mal_formee_refusee(action):
    with pytest.raises(ValidationError):
        EntreeAudit(action=action)


# ---------- Workflow
def test_document_va_au_comite_sans_demandeur():
    wf = WorkflowEnMemoire()
    assert isinstance(wf, ServiceWorkflow)
    d = wf.soumettre(TypeObjet.DOCUMENT, "D0123", None, resume="Nouvelle circulaire")
    assert d.etat is EtatValidation.EN_ATTENTE_COMITE
    assert d.expert_id is None and d.demandeur_id is None
    assert wf.lire(d.id) == d


def test_document_avec_expert_refuse():
    with pytest.raises(SoumissionInvalide):
        WorkflowEnMemoire().soumettre(TypeObjet.DOCUMENT, "D0123", None, expert_id="U9")


def test_reponse_va_a_l_expert_choisi():
    d = WorkflowEnMemoire().soumettre(
        TypeObjet.REPONSE, "R1", utilisateur_factice(), expert_id="U-EXPERT"
    )
    assert d.etat is EtatValidation.EN_ATTENTE_EXPERT
    assert d.expert_id == "U-EXPERT"


def test_reponse_sans_expert_ou_sans_collaborateur_refusee():
    wf = WorkflowEnMemoire()
    with pytest.raises(SoumissionInvalide):
        wf.soumettre(TypeObjet.REPONSE, "R1", utilisateur_factice())
    with pytest.raises(SoumissionInvalide):
        wf.soumettre(TypeObjet.REPONSE, "R1", None, expert_id="U-EXPERT")
    with pytest.raises(SoumissionInvalide):
        wf.soumettre(TypeObjet.REPONSE, "R1", utilisateur_factice(Role.COMITE_RISQUES),
                     expert_id="U-EXPERT")


def test_une_seule_demande_ouverte_par_objet():
    wf = WorkflowEnMemoire()
    wf.soumettre(TypeObjet.DOCUMENT, "D0123", None)
    with pytest.raises(SoumissionInvalide):
        wf.soumettre(TypeObjet.DOCUMENT, "D0123", None)
    wf.soumettre(TypeObjet.DOCUMENT, "D0124", None)  # autre objet : accepté


def test_soumission_ecrite_dans_l_audit():
    audit = AuditEnMemoire()
    WorkflowEnMemoire(audit).soumettre(TypeObjet.DOCUMENT, "D0123", None)
    (entree,) = audit.lister(action="validation.soumise")
    assert entree.objet_type == "document" and entree.objet_id == "D0123"
    assert entree.acteur_id is None


# ---------- Messages WebSocket
SOURCE = SourceCitee(
    document_id="D0001", passage_id="D0001-P0012", reference="Décret n° 2009-349, art. 12",
    extrait="…", statut_juridique="en_vigueur", version=2,
)


def test_aller_retour_de_chaque_type_de_message():
    messages = [
        MessageEtape(etape="recherche"),
        MessageSources(sources=[SOURCE]),
        MessageTexte(delta="Selon l'article 12, "),
        MessageScore(score=0.72, categorie=2, necessite_validation=True,
                     regles_appliquees=["sujet_sensible"]),
        MessageFin(reponse_id="R1", langue="fr"),
    ]
    for m in messages:
        assert lire_message(ecrire_message(m)) == m


def test_le_type_choisit_le_bon_modele():
    m = lire_message('{"type": "erreur", "code": "service_indisponible", "message": "..."}')
    assert m.type == "erreur" and m.code == "service_indisponible"


def test_champs_absents_omis_a_l_ecriture():
    assert "libelle" not in json.loads(ecrire_message(MessageEtape(etape="analyse")))


@pytest.mark.parametrize("brut", [
    '{"type": "inconnu"}',
    '{"type": "score", "score": 1.5, "categorie": 1, "necessite_validation": false}',
    '{"type": "score", "score": 0.5, "categorie": 4, "necessite_validation": false}',
    '{"type": "etape", "etape": "autre"}',
    '{"type": "fin", "reponse_id": "R1", "langue": "en"}',
])
def test_messages_invalides_refuses(brut):
    with pytest.raises(ValidationError):
        lire_message(brut)


def test_source_avec_identifiant_de_document_invalide_refusee():
    with pytest.raises(ValidationError):
        SourceCitee(document_id="12", passage_id="p", reference="r", extrait="e",
                    statut_juridique="abroge")
