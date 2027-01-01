"""Tests de charger_doc.py : python -m pytest scripts/tests/test_charger_doc.py
Aucune base ni MinIO : on teste la préparation des lignes et les requêtes SQL émises (faux curseur).
Les fichiers et les empreintes sont fabriqués dans un dossier temporaire (jamais de vrai matricule ni de vrai PDF)."""
import hashlib
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import charger_doc as cd


def fabriquer(tmp_path, i="D0001", contenu=b"%PDF-test", **kw):
    """Une ligne d'inventaire valide + son fichier dans tmp_path."""
    nom = f"{i}.pdf"
    (tmp_path / nom).write_bytes(contenu)
    ligne = dict(id=i, fichier_source=nom, nom_stable=f"{i}_test.pdf", dossier_cible="Fiscal", titre=f"Texte {i}",
                 type="loi", numero="2020-1", date_texte="09/02/2020", autorite="Parlement", domaine="fiscal",
                 langue="fr", statut_connu="inconnu", url_officielle="https://exemple.tn/x", doublon_de="",
                 sha256=hashlib.sha256(contenu).hexdigest(), type_corpus="fiscal", a_verifier="non")
    ligne.update(kw)
    return ligne


def preparer(tmp_path, *lignes):
    avert = Counter()
    docs, _doublons, _absents, erreurs = cd.preparer(list(lignes), tmp_path, avertissements=avert)
    return docs, erreurs, avert


# ---------------------------------------------------------------- date_texte
def test_date_texte_complete_en_iso():
    assert cd.date_texte_partielle("09/02/2020", cd.lire_date("09/02/2020")) == "2020-02-09"


def test_date_texte_horodatage_minuit_en_iso():
    s = "2009-02-09 00:00:00"
    assert cd.date_texte_partielle(s, cd.lire_date(s)) == "2009-02-09"


def test_date_texte_annee_seule_reste_annee():
    assert cd.date_texte_partielle("2016", cd.lire_date("2016")) == "2016"


def test_date_texte_vide_donne_none():
    assert cd.date_texte_partielle("", cd.lire_date("")) is None


def test_date_texte_respecte_la_contrainte_de_la_base(tmp_path):
    # regex de la migration 006 : 2016, 2016-09 ou 2016-09-30
    for brut in ("09/02/2020", "2009-02-09 00:00:00", "2016", ""):
        docs, erreurs, _ = preparer(tmp_path, fabriquer(tmp_path, date_texte=brut))
        assert not erreurs
        v = docs[0]["date_texte"]
        assert v is None or re.match(r"^[0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?$", v)


# ---------------------------------------------------------------- type_corpus
def test_type_corpus_valide_est_transmis(tmp_path):
    for valeur in sorted(cd.TYPES_CORPUS):
        docs, erreurs, _ = preparer(tmp_path, fabriquer(tmp_path, type_corpus=valeur))
        assert not erreurs
        assert docs[0]["type_corpus"] == valeur


def test_type_corpus_invalide_est_refuse(tmp_path):
    docs, erreurs, _ = preparer(tmp_path, fabriquer(tmp_path, type_corpus="fiscalite"))
    assert not docs
    assert len(erreurs) == 1 and "type_corpus" in erreurs[0] and "fiscalite" in erreurs[0]


def test_type_corpus_vide_donne_none_et_un_avertissement(tmp_path):
    docs, erreurs, avert = preparer(tmp_path, fabriquer(tmp_path, type_corpus=""))
    assert not erreurs
    assert docs[0]["type_corpus"] is None
    assert any("type_corpus vide" in k for k in avert)


def test_inventaire_sans_colonne_type_corpus_ne_plante_pas(tmp_path):
    ligne = fabriquer(tmp_path)
    del ligne["type_corpus"]
    docs, erreurs, _ = preparer(tmp_path, ligne)
    assert not erreurs and docs[0]["type_corpus"] is None


def test_les_colonnes_ajoutees_sont_mises_a_jour_par_maj():
    assert "type_corpus" in cd.CHAMPS_MAJ and "date_texte" in cd.CHAMPS_MAJ
    assert cd.CHAMPS_ENUM <= set(cd.CHAMPS_MAJ)


# ---------------------------------------------------------------- SQL (faux curseur)
class FauxCurseur:
    def __init__(self, ligne_en_base=None):
        self.requetes = []
        self.ligne_en_base = ligne_en_base

    def execute(self, sql, params=None):
        self.requetes.append((sql, params))

    def fetchone(self):
        return self.ligne_en_base


def test_insertion_ecrit_type_corpus_et_date_texte(tmp_path):
    docs, _, _ = preparer(tmp_path, fabriquer(tmp_path, type_corpus="fiscal et juridique"))
    cur = FauxCurseur()
    cd.inserer(cur, docs, [], maj=False)
    sql, params = cur.requetes[0]
    assert sql.startswith("INSERT INTO documents")
    assert "type_corpus" in sql and "date_texte" in sql
    assert params["type_corpus"] == "fiscal et juridique" and params["date_texte"] == "2020-02-09"
    # la clé de chaque paramètre du SQL existe bien dans le document
    for colonne in re.findall(r"%\((\w+)\)s", sql):
        assert colonne in params


def test_maj_met_a_jour_si_type_corpus_ou_date_texte_different(tmp_path):
    docs, _, _ = preparer(tmp_path, fabriquer(tmp_path, type_corpus="fiscal"))
    d = docs[0]
    # état de la base avant : type_corpus et date_texte vides (cas des 816 documents déjà chargés)
    avant = tuple(None if c in ("type_corpus", "date_texte") else d[c] for c in cd.CHAMPS_MAJ)
    cur = FauxCurseur(ligne_en_base=avant)
    assert cd.inserer(cur, [], [d], maj=True) == 1
    sql_select = cur.requetes[0][0]
    assert "type_corpus::text" in sql_select and "langue::text" in sql_select and "date_texte" in sql_select
    assert cur.requetes[1][0].startswith("UPDATE documents SET")
    assert "type_corpus = %(type_corpus)s" in cur.requetes[1][0]


def test_maj_ne_touche_pas_un_document_identique(tmp_path):
    docs, _, _ = preparer(tmp_path, fabriquer(tmp_path))
    d = docs[0]
    cur = FauxCurseur(ligne_en_base=tuple(d[c] for c in cd.CHAMPS_MAJ))
    assert cd.inserer(cur, [], [d], maj=True) == 0
    assert len(cur.requetes) == 1          # seulement le SELECT, aucun UPDATE


def test_date_publication_reste_une_date(tmp_path):
    docs, _, _ = preparer(tmp_path, fabriquer(tmp_path))
    assert docs[0]["date_publication"] == date(2020, 2, 9)
