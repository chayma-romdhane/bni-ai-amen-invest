from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from contracts.en_attente import (
    DocumentEnAttente,
    EnAttenteEnMemoire,
    ReferenceTexte,
    RelationProposee,
    ServiceDocumentsEnAttente,
    exemple_texte_modificatif,
)

REF = ReferenceTexte(titre="T", type="décret", autorite="Gouvernement", domaine="fiscal",
                     langue="fr")


def doc(**kw) -> DocumentEnAttente:
    base = {"document_id": "D0100", "origine": "depot", "etat": "pret_pour_validation",
            "sha256": "b" * 64, "reference": REF, "classement": "nouveau_texte"}
    return DocumentEnAttente(**{**base, **kw})


def test_exemple_valide_et_serialisable():
    d = exemple_texte_modificatif()
    assert DocumentEnAttente.model_validate_json(d.model_dump_json()) == d


def test_document_detecte_peut_ne_pas_etre_classe():
    d = doc(etat="detecte", classement=None)
    assert d.classement is None


def test_pret_pour_validation_exige_un_classement():
    with pytest.raises(ValidationError):
        doc(etat="pret_pour_validation", classement=None)


def test_portee_seulement_pour_abroge():
    with pytest.raises(ValidationError):
        RelationProposee(type="modifie", cible_id="D0001", portee="partielle")
    assert RelationProposee(type="abroge", cible_id="D0001", portee="totale").portee == "totale"


def test_nouveau_texte_sans_rattachement():
    assert doc().texte_rattache_id is None


@pytest.mark.parametrize("c", ["nouvelle_version", "texte_modificatif", "texte_abrogatif"])
def test_autres_classements_exigent_le_texte_rattache(c):
    with pytest.raises(ValidationError):
        doc(classement=c)


def test_modificatif_exige_les_articles_touches():
    with pytest.raises(ValidationError):
        doc(classement="texte_modificatif", texte_rattache_id="D0001")


def test_echec_exige_erreur():
    with pytest.raises(ValidationError):
        doc(etat="echec")
    assert doc(etat="echec", erreur="OCR impossible").erreur


def test_sha256_longueur():
    with pytest.raises(ValidationError):
        doc(sha256="abc")


def test_pas_son_propre_doublon():
    from contracts.en_attente import Doublon
    with pytest.raises(ValidationError):
        doc(doublon=Doublon(de="D0100", exact=True, similarite=1.0))


def test_relation_sans_cible():
    with pytest.raises(ValidationError):
        RelationProposee(type="cite")
    assert RelationProposee(type="cite", cible_citee="Loi 2009-16")


def test_stub_liste_et_lecture():
    ancien = doc(document_id="D0100", detecte_le=datetime(2026, 1, 1, tzinfo=UTC))
    recent = exemple_texte_modificatif()
    s = EnAttenteEnMemoire([ancien, recent])
    assert isinstance(s, ServiceDocumentsEnAttente)
    assert [d.document_id for d in s.lister()] == ["D0099", "D0100"]
    assert [d.document_id for d in s.lister(origine="depot")] == ["D0100"]
    assert s.lire("D0100").document_id == "D0100"
    assert s.lire("D9999") is None


def test_stub_renvoie_des_copies():
    s = EnAttenteEnMemoire([exemple_texte_modificatif()])
    s.lire("D0099").resume = "modifié"
    assert s.lire("D0099").resume != "modifié"


def test_interface_en_lecture_seule():
    """Rien n'est écrit dans la base avant la validation du comité : l'interface n'expose que de la lecture."""
    publiques = {n for n in dir(ServiceDocumentsEnAttente) if not n.startswith("_")}
    assert publiques == {"lister", "lire"}


def test_relation_proposee_porte_confiance_et_extrait():
    r = RelationProposee(type="modifie", cible_id="D0001", extrait="L'article 12 est modifié")
    assert r.confiance == "moyenne" and r.extrait.startswith("L'article")
