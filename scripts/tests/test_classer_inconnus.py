"""Tests de classer_inconnus.py : python -m pytest scripts/tests/test_classer_inconnus.py
Données fabriquées (ids et titres factices), aucun fichier réel."""
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import classer_inconnus as ci


def doc(i, statut="inconnu", **kw):
    r = {"id": i, "titre": f"Texte {i}", "statut_connu": statut, "fichier_source": f"{i}.pdf", "doublon_de": "",
         "type": "loi", "numero": "", "date_texte": "", "langue": "fr", "type_corpus": "fiscal",
         "dossier_cible": "Fiscal", "a_verifier": "non"}
    r.update(kw)
    return r


def rel(source, cible, relation="cite", sens="sortante", valide="", portee="", confiance="haute", extrait="",
        articles="", pages="1"):
    return {"source_id": source, "cible_id": cible, "relation": relation, "sens": sens, "valide": valide,
            "portee": portee, "confiance": confiance, "extrait": extrait, "articles_cibles": articles,
            "pages": pages, "a_valider": "oui" if relation in ("abroge", "modifie", "remplace") else "non"}


def par_id(lignes):
    return {x["id"]: x for x in lignes}


def test_classement_par_nombre_de_citants_puis_mentions():
    rows = [doc("D0001"), doc("D0002"), doc("D0003"), doc("D0010", "en_vigueur"), doc("D0011", "en_vigueur")]
    relations = [rel("D0010", "D0001"), rel("D0011", "D0001"),          # D0001 : 2 citants
                 rel("D0010", "D0002"), rel("D0010", "D0002", "renvoie_a")]  # D0002 : 1 citant, 2 mentions
    res = ci.classer(rows, relations)
    assert [x["id"] for x in res] == ["D0001", "D0002", "D0003"]
    assert [x["rang"] for x in res] == [1, 2, 3]
    assert res[0]["nb_citants"] == 2 and res[1]["nb_citants"] == 1 and res[1]["nb_mentions"] == 2
    assert res[2]["nb_citants"] == 0 and "jamais cité" in res[2]["piste"]


def test_seuls_les_statuts_inconnus_sont_classes():
    rows = [doc("D0001"), doc("D0002", "abroge"), doc("D0003", "modifie")]
    assert [x["id"] for x in ci.classer(rows, [])] == ["D0001"]


def test_les_traductions_ne_sont_pas_des_citations():
    rows = [doc("D0001"), doc("D0002")]
    res = par_id(ci.classer(rows, [rel("D0002", "D0001", "traduction_de")]))
    assert res["D0001"]["nb_citants"] == 0


def test_auto_citation_ignoree():
    res = par_id(ci.classer([doc("D0001")], [rel("D0001", "D0001")]))
    assert res["D0001"]["nb_citants"] == 0


def test_relation_rejetee_a_la_relecture_ignoree_mais_pas_les_autres():
    rows = [doc("D0001"), doc("D0002")]
    relations = [rel("D0002", "D0001", valide="non"), rel("D0002", "D0001", valide="oui"),
                 rel("D0002", "D0001", valide="")]
    assert par_id(ci.classer(rows, relations))["D0001"]["nb_mentions"] == 2


def test_un_citant_compte_une_fois_meme_avec_plusieurs_mentions():
    rows = [doc("D0001"), doc("D0002")]
    res = par_id(ci.classer(rows, [rel("D0002", "D0001"), rel("D0002", "D0001", "modifie")]))
    assert res["D0001"]["nb_citants"] == 1 and res["D0001"]["nb_mentions"] == 2


def test_effets_sortante_le_texte_cite_est_affecte():
    rows = [doc("D0001"), doc("D0002"), doc("D0003")]
    relations = [rel("D0002", "D0001", "abroge"), rel("D0003", "D0001", "remplace")]
    x = par_id(ci.classer(rows, relations))["D0001"]
    assert x["nb_abroge"] == 2 and "abrogé" in x["piste"]


def test_abrogation_partielle_est_une_modification():
    rows = [doc("D0001"), doc("D0002", "en_vigueur")]
    x = par_id(ci.classer(rows, [rel("D0002", "D0001", "abroge", portee="partielle")]))["D0001"]
    assert x["nb_abroge"] == 0 and x["nb_modifie"] == 1 and "modifié" in x["piste"]


def test_abrogation_totale_ou_sans_portee_est_une_abrogation():
    rows = [doc("D0001"), doc("D0002", "en_vigueur")]
    for portee in ("totale", ""):
        x = par_id(ci.classer(rows, [rel("D0002", "D0001", "abroge", portee=portee)]))["D0001"]
        assert x["nb_abroge"] == 1 and x["nb_modifie"] == 0


def test_remplacement_peu_sur_est_une_modification():
    rows = [doc("D0001"), doc("D0002", "en_vigueur")]
    x = par_id(ci.classer(rows, [rel("D0002", "D0001", "remplace", confiance="moyenne")]))["D0001"]
    assert x["nb_abroge"] == 0 and x["nb_modifie"] == 1


def test_effets_entrante_le_texte_lu_est_affecte():
    # D0001 (lu) est annoté « modifié par D0002 » : relation entrante, cible = D0002 qui agit sur D0001
    rows = [doc("D0001"), doc("D0002", "en_vigueur")]
    res = par_id(ci.classer(rows, [rel("D0001", "D0002", "modifie", sens="entrante")]))
    assert res["D0001"]["nb_modifie"] == 1 and "modifié" in res["D0001"]["piste"]
    assert res["D0001"]["nb_citants"] == 0     # D0001 n'est pas cité : c'est D0002 qui l'est


def test_citation_d_un_doublon_comptee_pour_l_original():
    rows = [doc("D0001", fichier_source="a.pdf"),
            doc("D0002", fichier_source="b.pdf", doublon_de="a.pdf", statut="inconnu"),
            doc("D0003", "en_vigueur")]
    res = par_id(ci.classer(rows, [rel("D0003", "D0002")]))
    assert "D0002" not in res                      # un doublon n'est pas chargé : pas classé
    assert res["D0001"]["nb_citants"] == 1


def test_relation_visant_plusieurs_ids_compte_pour_chacun():
    rows = [doc("D0001"), doc("D0002"), doc("D0003", "en_vigueur")]
    res = par_id(ci.classer(rows, [rel("D0003", "D0001|D0002", "abroge")]))
    assert res["D0001"]["nb_citants"] == 1 and res["D0002"]["nb_citants"] == 1
    assert res["D0001"]["nb_abroge"] == 1 and res["D0002"]["nb_abroge"] == 1


def test_ecriture_et_main_de_bout_en_bout(tmp_path, capsys):
    inv, relf, sortie = tmp_path / "inv.csv", tmp_path / "rel.csv", tmp_path / "sortie.csv"
    rows = [doc("D0001"), doc("D0002", "en_vigueur")]
    with open(inv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    with open(relf, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rel("a", "b")), delimiter=";")
        w.writeheader()
        w.writerow(rel("D0002", "D0001", "abroge"))
    assert ci.main(["--inventaire", str(inv), "--relations", str(relf), "--sortie", str(sortie)]) == 0
    lu = list(csv.DictReader(sortie.read_text(encoding="utf-8-sig").splitlines(), delimiter=";"))
    assert lu[0]["id"] == "D0001" and lu[0]["nb_abroge"] == "1" and lu[0]["rang"] == "1"
    assert "1 documents au statut inconnu" in capsys.readouterr().out


def test_colonne_manquante_arrete_proprement(tmp_path):
    inv, relf = tmp_path / "inv.csv", tmp_path / "rel.csv"
    inv.write_text("id;statut_connu;fichier_source\nD0001;inconnu;a.pdf\n", encoding="utf-8")
    relf.write_text("a;b\n1;2\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        ci.main(["--inventaire", str(inv), "--relations", str(relf), "--sortie", str(tmp_path / "s.csv")])


def test_fiche_contient_les_phrases_et_respecte_le_seuil():
    rows = [doc("D0001", titre="Loi de finances A"), doc("D0002", titre="Loi de finances B"),
            doc("D0003", "en_vigueur", titre="Code X"), doc("D0004", "en_vigueur"), doc("D0005", "en_vigueur")]
    relations = [rel("D0003", "D0001", "abroge", portee="partielle", articles="5 et 6",
                     extrait="Sont abrogés les articles 5 et 6 | de la loi A"),
                 rel("D0004", "D0001"), rel("D0005", "D0001"), rel("D0003", "D0002")]
    lignes = ci.classer(rows, relations)
    fiche = ci.fiche_markdown(lignes, rows, seuil=3)
    assert "D0001" in fiche and "D0002" not in fiche.split("## 1.")[1]   # D0002 n'a qu'un citant : hors fiche
    assert "Sont abrogés les articles 5 et 6 / de la loi A" in fiche     # « | » remplacé : le tableau reste valide
    assert "Code X" in fiche and "partielle" in fiche and "Décision :" in fiche


def test_fiche_texte_sans_effet_le_dit():
    rows = [doc("D0001"), doc("D0002", "en_vigueur")]
    fiche = ci.fiche_markdown(ci.classer(rows, [rel("D0002", "D0001")]), rows, seuil=1)
    assert "Aucune relation d'effet détectée" in fiche


def test_fiche_limite_le_nombre_de_lignes_de_preuve():
    rows = [doc("D0001")] + [doc(f"D01{n:02d}", "en_vigueur") for n in range(20)]
    relations = [rel(f"D01{n:02d}", "D0001", "modifie") for n in range(20)]
    fiche = ci.fiche_markdown(ci.classer(rows, relations), rows, seuil=1)
    assert fiche.count("| modifie (modifie) |") == ci.MAX_PREUVES and "+ 5 autres" in fiche


def test_main_ecrit_la_fiche(tmp_path):
    inv, relf = tmp_path / "inv.csv", tmp_path / "rel.csv"
    rows = [doc("D0001"), doc("D0002", "en_vigueur")]
    with open(inv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    with open(relf, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rel("a", "b")), delimiter=";")
        w.writeheader()
        w.writerow(rel("D0002", "D0001", "modifie", extrait="Est modifié l'article 3"))
    fiche = tmp_path / "fiche.md"
    ci.main(["--inventaire", str(inv), "--relations", str(relf), "--sortie", str(tmp_path / "s.csv"),
             "--fiche", str(fiche), "--seuil", "1"])
    assert "Est modifié l'article 3" in fiche.read_text(encoding="utf-8")