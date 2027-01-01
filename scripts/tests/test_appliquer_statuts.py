"""Tests de appliquer_statuts.py : python -m pytest scripts/tests/test_appliquer_statuts.py
Données fabriquées (ids et titres factices)."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import appliquer_statuts as ap

COLS = ["id", "titre", "fichier_source", "statut_connu", "statut_auto", "remarques", "doublon_de", "sha256"]


def ligne(i, source="jibaya/lf/x.pdf", statut="inconnu", **kw):
    r = dict.fromkeys(COLS, "")
    r.update(id=i, titre=f"Texte {i} قانون", fichier_source=source, statut_connu=statut, statut_auto="oui",
             sha256="ab" * 8)
    r.update(kw)
    return r


def ecrire_csv(chemin, lignes, colonnes=COLS, delimiteur=";"):
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colonnes, delimiter=delimiteur)
        w.writeheader()
        w.writerows(lignes)


def decision(i, statut="modifie", source="modifiée par D0002"):
    return {"id": i, "statut_connu": statut, "source": source}


def test_decision_valide_dans_le_perimetre():
    ch, refus, inch = ap.preparer([ligne("D0001")], [decision("D0001")], seulement="jibaya/")
    assert len(ch) == 1 and not refus and not inch


def test_hors_perimetre_refuse():
    rows = [ligne("D0001", source="CMF/x.pdf")]
    ch, refus, _ = ap.preparer(rows, [decision("D0001")], seulement="jibaya/")
    assert not ch and "hors périmètre" in refus[0]


def test_sans_perimetre_tout_est_autorise():
    rows = [ligne("D0001", source="CMF/x.pdf")]
    assert len(ap.preparer(rows, [decision("D0001")])[0]) == 1


def test_statut_invalide_id_inconnu_source_vide_doublons():
    rows = [ligne("D0001"), ligne("D0002", doublon_de="a.pdf")]
    ch, refus, _ = ap.preparer(rows, [decision("D0001", "abrogé"), decision("D9999"), decision("D0002"),
                                      decision("D0001", "modifie", "")])
    assert not ch
    texte = " | ".join(refus)
    assert "invalide" in texte and "absent de l'inventaire" in texte and "doublon exact" in texte
    assert "présent plusieurs fois" in texte


def test_source_vide_refusee():
    assert "source" in ap.preparer([ligne("D0001")], [decision("D0001", source="")])[1][0]


def test_statut_deja_qualifie_jamais_ecrase_sauf_option():
    rows = [ligne("D0001", statut="en_vigueur")]
    ch, refus, _ = ap.preparer(rows, [decision("D0001", "modifie")])
    assert not ch and "non écrasé" in refus[0]
    assert len(ap.preparer(rows, [decision("D0001", "modifie")], ecraser=True)[0]) == 1


def test_meme_statut_est_inchange_pas_un_refus():
    ch, refus, inch = ap.preparer([ligne("D0001", statut="modifie")], [decision("D0001", "modifie")])
    assert not ch and not refus and len(inch) == 1


def test_appliquer_met_a_jour_statut_auto_et_remarques():
    rows = [ligne("D0001"), ligne("D0002", remarques="note existante")]
    ch, _, _ = ap.preparer(rows, [decision("D0001"), decision("D0002")])
    ap.appliquer(rows, ch)
    assert rows[0]["statut_connu"] == "modifie" and rows[0]["statut_auto"] == "non"
    assert rows[0]["remarques"] == "statut modifie : modifiée par D0002"
    assert rows[1]["remarques"] == "note existante | statut modifie : modifiée par D0002"


def test_main_simulation_n_ecrit_rien(tmp_path, capsys):
    inv, dec = tmp_path / "inv.csv", tmp_path / "dec.csv"
    ecrire_csv(inv, [ligne("D0001")])
    ecrire_csv(dec, [decision("D0001")], ["id", "statut_connu", "source"])
    avant = inv.read_bytes()
    assert ap.main(["--inventaire", str(inv), "--decisions", str(dec), "--seulement", "jibaya/"]) == 0
    assert inv.read_bytes() == avant and not list(tmp_path.glob("*.avant_statuts_*"))
    assert "Simulation" in capsys.readouterr().out


def test_main_appliquer_ecrit_sauvegarde_et_conserve_le_reste(tmp_path):
    inv, dec = tmp_path / "inv.csv", tmp_path / "dec.csv"
    ecrire_csv(inv, [ligne("D0001"), ligne("D0002", source="CMF/y.pdf")], delimiteur=",")   # lu en « , », écrit en « ; »
    ecrire_csv(dec, [decision("D0001")], ["id", "statut_connu", "source"])
    assert ap.main(["--inventaire", str(inv), "--decisions", str(dec), "--seulement", "jibaya/", "--appliquer"]) == 0
    sauvegardes = list(tmp_path.glob("inv.avant_statuts_*.csv"))
    assert len(sauvegardes) == 1
    relu, colonnes = ap.lire(inv)
    assert colonnes == COLS and len(relu) == 2
    assert relu[0]["statut_connu"] == "modifie" and relu[1]["statut_connu"] == "inconnu"   # D0002 intact
    assert relu[0]["titre"] == "Texte D0001 قانون" and relu[0]["sha256"] == "ab" * 8     # arabe et empreinte conservés
    assert inv.read_bytes().startswith(b"\xef\xbb\xbf") and b";" in inv.read_bytes().splitlines()[0]


def test_main_refus_n_ecrit_rien(tmp_path):
    inv, dec = tmp_path / "inv.csv", tmp_path / "dec.csv"
    ecrire_csv(inv, [ligne("D0001"), ligne("D0002", source="CMF/y.pdf")])
    ecrire_csv(dec, [decision("D0001"), decision("D0002")], ["id", "statut_connu", "source"])
    avant = inv.read_bytes()
    assert ap.main(["--inventaire", str(inv), "--decisions", str(dec), "--seulement", "jibaya/", "--appliquer"]) == 1
    assert inv.read_bytes() == avant
