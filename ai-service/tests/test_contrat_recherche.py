from datetime import date

import pytest
from pydantic import ValidationError

from contracts.recherche import (
    PassageTrouve,
    RechercheEnMemoire,
    RechercheIndisponible,
    ServiceRecherche,
    est_applicable,
)


def passage(num, texte, **champs):
    base = {
        "id": f"D0001-P{num:04d}", "document_id": "D0001", "texte": texte,
        "reference": f"Décret n° 2009-349, art. {num}", "article": f"Article {num}",
        "version": 1, "statut": "en_vigueur", "langue": "fr", "score": 0.0,
    }
    base.update(champs)
    return PassageTrouve(**base)


CORPUS = [
    passage(1, "taux de la retenue à la source sur les dividendes", type_corpus="fiscal"),
    passage(2, "retenue à la source ancienne règle", date_debut_effet=date(2000, 1, 1),
            date_fin_effet=date(2010, 1, 1), statut="modifie", type_corpus="fiscal"),
    passage(3, "retenue à la source texte abrogé", statut="abroge", type_corpus="juridique"),
    passage(4, "retenue à la source nouvelle règle", date_debut_effet=date(2010, 1, 1),
            version=2, statut="modifie", type_corpus="fiscal et juridique"),
    passage(5, "règles de gouvernance des intermédiaires", type_corpus="juridique"),
]
RECH = RechercheEnMemoire(CORPUS, aujourdhui=date(2026, 12, 8))


def test_respecte_le_protocol():
    assert isinstance(RECH, ServiceRecherche)


def test_applicabilite_aux_bornes():
    p = passage(1, "x", date_debut_effet=date(2010, 1, 1), date_fin_effet=date(2020, 1, 1))
    assert not est_applicable(p, date(2009, 12, 31))
    assert est_applicable(p, date(2010, 1, 1))         # début inclus
    assert est_applicable(p, date(2019, 12, 31))
    assert not est_applicable(p, date(2020, 1, 1))     # fin exclue


def test_bornes_inconnues_n_ecartent_pas_le_passage():
    assert est_applicable(passage(1, "x"), date(1990, 1, 1))


def test_date_par_defaut_est_aujourdhui_et_ecarte_les_passages_periimes():
    ids = [p.id for p in RECH.search("retenue à la source")]
    assert "D0001-P0002" not in ids                     # fin d'effet en 2010
    assert {"D0001-P0001", "D0001-P0004"} <= set(ids)


def test_recherche_a_une_date_passee_renvoie_l_ancienne_version():
    ids = [p.id for p in RECH.search("retenue à la source", date=date(2005, 6, 1))]
    assert "D0001-P0002" in ids and "D0001-P0004" not in ids


def test_abroges_ecartes_sauf_demande():
    assert "D0001-P0003" not in [p.id for p in RECH.search("retenue à la source")]
    avec = RECH.search("retenue à la source", inclure_abroges=True)
    assert "D0001-P0003" in [p.id for p in avec]


def test_filtre_par_corpus():
    juridique = ["juridique", "fiscal et juridique"]
    ids = {p.id for p in RECH.search("retenue à la source", type_corpus=juridique,
                                     inclure_abroges=True)}
    assert ids == {"D0001-P0003", "D0001-P0004"}


def test_tri_par_score_decroissant_et_limite_k():
    res = RECH.search("retenue à la source dividendes", k=2)
    assert len(res) == 2
    assert res[0].score >= res[1].score
    assert res[0].id == "D0001-P0001"
    assert all(0.0 <= p.score <= 1.0 for p in res)


def test_aucun_resultat_donne_une_liste_vide_pas_une_erreur():
    assert RECH.search("zzzz introuvable") == []


@pytest.mark.parametrize("k", [0, 51])
def test_k_hors_bornes_refuse(k):
    with pytest.raises(ValueError):
        RECH.search("retenue", k=k)


def test_passage_incoherent_refuse():
    with pytest.raises(ValidationError):
        passage(1, "x", document_id="D0002")                       # id d'un autre document
    with pytest.raises(ValidationError):
        passage(1, "x", date_debut_effet=date(2020, 1, 1), date_fin_effet=date(2019, 1, 1))
    with pytest.raises(ValidationError):
        passage(1, "x", statut="autre")


def test_indisponibilite_distincte_de_l_absence_de_source():
    assert not issubclass(RechercheIndisponible, ValueError)
