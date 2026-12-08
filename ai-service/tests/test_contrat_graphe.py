from datetime import date

import pytest
from pydantic import ValidationError

from contracts.graphe import (
    Arete,
    GrapheEnMemoire,
    ServiceGraphe,
    VersionArticle,
    cle_article,
    cles_articles,
)

AUJOURDHUI = date(2026, 12, 8)


def graphe() -> GrapheEnMemoire:
    return GrapheEnMemoire(
        versions={
            ("D0001", "Article 12"): [
                VersionArticle(version=1, date_debut_effet=date(2010, 1, 1),
                               date_fin_effet=date(2026, 10, 1), statut="modifie"),
                VersionArticle(version=2, date_debut_effet=date(2026, 10, 1),
                               statut="en_vigueur", modifie_par="D0099"),
            ],
            ("D0001", "Article 5"): [VersionArticle(version=1, statut="abroge",
                                                   date_fin_effet=date(2020, 1, 1))],
        },
        aretes=[
            Arete(source_id="D0099", cible_id="D0001", type="modifie", articles="art. 12",
                  date_effet=date(2026, 10, 1)),
            Arete(source_id="D0050", cible_id="D0001", type="abroge", articles="Article 5",
                  date_effet=date(2020, 1, 1), portee="partielle"),
            Arete(source_id="D0002", cible_id="D0001", type="traduction_de"),
            Arete(source_id="D0003", cible_id="D0099", type="cite"),
            Arete(source_id="D0004", cible_id="D0003", type="cite"),
            Arete(source_id="D0077", cible_id="D0001", type="modifie", validee=False),
        ],
        langues={"D0001": "fr", "D0002": "ar"},
        aujourdhui=AUJOURDHUI,
    )


def test_respecte_le_protocole():
    assert isinstance(graphe(), ServiceGraphe)


def test_statut_a_une_date_passee_et_actuelle():
    g = graphe()
    avant = g.statut_article("D0001", "Article 12", date(2025, 1, 1))
    assert (avant.statut, avant.version) == ("modifie", 1)
    maintenant = g.statut_article("D0001", "Article 12")
    assert (maintenant.statut, maintenant.version, maintenant.modifie_par) == (
        "en_vigueur", 2, "D0099")


def test_fin_exclue_debut_inclus():
    g = graphe()
    assert g.statut_article("D0001", "Article 12", date(2026, 10, 1)).version == 2
    assert g.statut_article("D0001", "Article 12", date(2026, 9, 30)).version == 1


def test_inconnu_si_absent_ou_avant_la_premiere_version():
    g = graphe()
    assert g.statut_article("D0001", "Article 99").statut == "inconnu"
    assert g.statut_article("D0001", "Article 12", date(2000, 1, 1)).statut == "inconnu"
    assert g.statut_article("D0001", "Article 12", date(2000, 1, 1)).version is None


def test_article_abroge():
    assert graphe().statut_article("D0001", "Article 5", date(2021, 1, 1)).statut == "inconnu"
    assert graphe().statut_article("D0001", "Article 5", date(2019, 1, 1)).statut == "abroge"


def test_versions_triees():
    assert [v.version for v in graphe().versions("D0001", "Article 12")] == [1, 2]
    assert graphe().versions("D0001", "Article 7") == []


def test_textes_lies_profondeur_1_ignore_non_validees():
    ids = [t.document_id for t in graphe().textes_lies("D0001")]
    assert sorted(ids) == ["D0002", "D0050", "D0099"]
    assert "D0077" not in ids and "D0001" not in ids


def test_textes_lies_profondeur_et_sens():
    liens = {t.document_id: t for t in graphe().textes_lies("D0001", profondeur=3)}
    assert liens["D0003"].profondeur == 2 and liens["D0003"].sens == "entrante"
    assert liens["D0004"].profondeur == 3
    assert "D0077" in {t.document_id for t in graphe().textes_lies("D0001",
                                                                   seulement_validees=False)}


def test_textes_lies_filtre_par_type():
    ids = [t.document_id for t in graphe().textes_lies("D0001", types=["abroge"])]
    assert ids == ["D0050"]


@pytest.mark.parametrize("p", [0, 4])
def test_profondeur_hors_limites(p):
    with pytest.raises(ValueError):
        graphe().textes_lies("D0001", profondeur=p)


def test_modificateurs_tries_par_date():
    docs = [m.document_id for m in graphe().textes_modificateurs("D0001")]
    assert docs == ["D0050", "D0099"]  # 2020 puis 2026 ; la relation non validée est exclue


def test_modificateurs_filtres_par_article():
    assert [m.document_id for m in graphe().textes_modificateurs("D0001", "Article 12")] == [
        "D0099"]
    assert [m.document_id for m in graphe().textes_modificateurs("D0001", "Article 5")] == [
        "D0050"]


def test_traduction():
    t = graphe().traduction("D0001")
    assert (t.document_id, t.langue) == ("D0002", "ar")
    retour = graphe().traduction("D0002")
    assert (retour.document_id, retour.langue) == ("D0001", "fr")
    assert graphe().traduction("D0003") is None


def test_cles_articles():
    assert cles_articles("art. 12 et 14") == ["12", "14"]
    assert cles_articles(None) == []
    assert cles_articles("Article 012") == ["12"]


def test_cle_article_bis_ter_et_arabe():
    assert cle_article("Article 12 bis") == "12-bis"
    assert cle_article("Article 12-ter") == "12-ter"
    assert cle_article("الفصل 12") == cle_article("Article 12") == "12"
    assert cle_article("الفصل 12 مكرر") == cle_article("Article 12 bis") == "12-bis"
    assert cle_article("الفصل 12 مكرر ثلاثا") == "12-ter"
    assert cle_article("الفصل ١٢") == "12"
    assert cle_article("Préambule") is None


def test_bis_distinct_de_larticle_de_base():
    g = GrapheEnMemoire(
        versions={("D0001", "Article 12"): [VersionArticle(version=1, statut="en_vigueur")],
                  ("D0001", "Article 12 bis"): [VersionArticle(version=1, statut="abroge")]},
        aujourdhui=AUJOURDHUI,
    )
    assert g.statut_article("D0001", "Article 12").statut == "en_vigueur"
    assert g.statut_article("D0001", "article 12 bis").statut == "abroge"
    assert g.statut_article("D0001", "الفصل 12").statut == "en_vigueur"


def test_portee_seulement_pour_abroge():
    with pytest.raises(ValidationError):
        Arete(source_id="D0099", cible_id="D0001", type="modifie", portee="partielle")


def test_version_periode_incoherente():
    with pytest.raises(ValidationError):
        VersionArticle(version=1, statut="modifie", date_debut_effet=date(2026, 1, 1),
                       date_fin_effet=date(2026, 1, 1))
