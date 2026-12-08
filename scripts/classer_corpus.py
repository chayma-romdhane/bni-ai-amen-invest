"""
Classement des documents de l'inventaire BNI-AI par corpus : juridique, fiscal ou "fiscal et juridique".

Ajoute trois colonnes à la fin de l'inventaire :
  - type_corpus      : juridique | fiscal | fiscal et juridique
  - regle_appliquee  : la règle qui a tranché (pour relecture)
  - a_verifier       : oui | non  (oui = cas de repli ou conflit, à relire à la main)

Règles, appliquées dans cet ordre (la première qui tranche gagne) :
  R1  Métadonnées fortes : type, domaine, dossier source.
  R2  Familles mixtes connues : capital-investissement, loi sur l'investissement.
  R3  Mots-clés du titre (FR et AR) : fiscal, juridique, ou les deux -> mixte.
  R4  Contenu des premières pages du PDF : score fiscal vs score juridique.
  R5  Repli : rien de concluant -> "fiscal et juridique", à vérifier.
  R6  Cohérence FR/AR : même type + numéro + date -> même corpus (la règle la plus forte l'emporte).

Utilisation (Windows PowerShell) :
  pip install pandas openpyxl pypdf
  python classer_corpus.py inventaire_excel.xlsx --pdf-root "C:\\Users\\yassmine el arbi\\OneDrive - SUPCOM\\5-projet tutoré\\ressources"

Sans --pdf-root, le script s'arrête aux règles R1 à R3 (+ R5, R6).
Le fichier d'origine n'est jamais modifié : le résultat est écrit dans <nom>_corpus.xlsx.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

# --------------------------------------------------------------------------------------
# Paramètres (à ajuster après la première exécution)
# --------------------------------------------------------------------------------------
JURIDIQUE = "juridique"
FISCAL = "fiscal"
MIXTE = "fiscal et juridique"

PAGES_A_LIRE = 8          # nombre de pages lues par PDF pour la règle R4
SCORE_MINIMUM = 6         # en dessous (fiscal + juridique), le contenu n'est pas concluant
PART_DOMINANTE = 0.60     # part du score total à partir de laquelle un domaine domine (= 1,5 fois l'autre)

# R1 - métadonnées
TYPES_FISCAUX = {"loi de finances", "projet de loi de finances", "document budgétaire"}
TYPES_JURIDIQUES = {
    "règlement cmf", "décision générale cmf", "décision ctaf", "règlement bvmt",
    "règle de fonctionnement tcl", "circulaire bct",
}
DOMAINES_FISCAUX = {"fiscal"}
DOMAINES_JURIDIQUES = {"marché financier", "post-marché / dépositaire", "lab-ft", "assurance"}
DOSSIERS_FISCAUX = {"loi finance", "avantages fiscaux"}

# R2 - familles mixtes (repérées dans le chemin du fichier source)
FAMILLES_MIXTES = [
    "capital investissement",
    "loi sur l'investissement",
    "loi dinvestissement",
]

# Lexiques pondérés. Les termes sont écrits sous forme normalisée (voir normaliser()) :
#   FR : minuscules, sans accents, apostrophes droites ; AR : alef/ya/ta marbuta unifiés.
LEXIQUE_FISCAL = {
    # français
    "impot sur le revenu": 3, "impot sur les societes": 3, "taxe sur la valeur ajoutee": 3,
    "irpp": 3, "retenue a la source": 3, "droits d'enregistrement": 3, "droit d'enregistrement": 3,
    "avantages fiscaux": 3, "avantage fiscal": 3, "note commune": 3, "benefice imposable": 3,
    "revenu imposable": 3, "acompte provisionnel": 3, "code de l'irpp": 3, "loi de finances": 2,
    "regime fiscal": 2, "degrevement": 2, "contribuable": 2, "droit de timbre": 2, "tva": 2,
    "minimum d'impot": 2, "budget de l'etat": 2, "fiscal": 1, "fiscale": 1, "fiscaux": 1,
    "fiscalite": 1, "impot": 1, "impots": 1, "imposable": 1, "taxe": 1, "exoneration": 1,
    "deduction": 1, "assiette": 1, "plus-value": 1,
    # arabe
    "الضريبه علي الدخل": 3, "الضريبه علي الشركات": 3, "الاداء علي القيمه المضافه": 3,
    "الاداء علي الدخل": 3, "الاداء علي الشركات": 3, "معاليم التسجيل": 3, "الخصم من المورد": 3,
    "امتيازات جبائيه": 3, "مذكره عامه": 3, "قانون الماليه": 2, "ميزانيه الدوله": 2,
    "المطالب بالاداء": 2, "جبائي": 2, "جبائيه": 2, "جبايه": 2, "ضريبي": 2, "ضريبيه": 2,
    "الضريبه": 2, "الاداء": 1, "طرح": 1, "اعفاء": 1,
}
LEXIQUE_JURIDIQUE = {
    # français
    "conseil du marche financier": 3, "intermediaire en bourse": 3, "organisme de placement collectif": 3,
    "organismes de placement collectif": 3, "opcvm": 3, "fonds commun de placement": 3,
    "appel public a l'epargne": 3, "blanchiment": 3, "financement du terrorisme": 3,
    "partenariat public-prive": 3, "marche financier": 2, "bourse": 2, "valeurs mobilieres": 2,
    "sicav": 2, "societe anonyme": 2, "societes commerciales": 2, "assemblee generale": 2,
    "conseil d'administration": 2, "agrement": 2, "depositaire": 2, "teneur de compte": 2,
    "emetteur": 2, "tribunal": 2, "code des changes": 3, "commerce exterieur": 2,
    "participation etrangere": 2, "changes": 2, "concession": 2, "procedures collectives": 2, "startup": 2,
    "statuts": 1, "procedure": 1, "sanction": 1, "contrat": 1, "autorisation": 1,
    # arabe
    "هيئه السوق الماليه": 3, "وسيط بالبورصه": 3, "مؤسسات التوظيف الجماعي": 3, "غسل الاموال": 3,
    "تمويل الارهاب": 3, "الشراكه بين القطاع العام والقطاع الخاص": 3, "السوق الماليه": 2,
    "البورصه": 2, "الاوراق الماليه": 2, "الشركات التجاريه": 2, "الجلسه العامه": 2,
    "مجلس الاداره": 2, "المحكمه": 2, "ترخيص": 1, "عقد": 1, "المودع": 1,
}

# Priorité des règles pour la cohérence FR/AR (plus petit = plus fort)
PRIORITE = {"R1": 1, "R2": 2, "R3": 3, "R4": 4, "R5": 9}

# --------------------------------------------------------------------------------------
# Normalisation et scores
# --------------------------------------------------------------------------------------
_DIACRITIQUES_AR = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")


def normaliser(texte: str) -> str:
    """Minuscules, sans accents (FR), formes arabes unifiées, espaces compactés."""
    if not isinstance(texte, str):
        return ""
    texte = unicodedata.normalize("NFKC", texte)          # formes de présentation arabes -> lettres de base
    texte = _DIACRITIQUES_AR.sub("", texte)               # harakat + tatweel
    texte = (texte.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
                  .replace("ى", "ي").replace("ة", "ه"))
    texte = texte.replace("’", "'").replace("`", "'")
    texte = "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", texte.lower()).strip()


def _motif(terme: str) -> re.Pattern:
    # Bornes de mot pour éviter "change" dans "changement" ; fonctionne aussi en arabe.
    return re.compile(r"(?<!\w)" + re.escape(terme) + r"(?!\w)")


_MOTIFS_F = {t: (_motif(t), p) for t, p in LEXIQUE_FISCAL.items()}
_MOTIFS_J = {t: (_motif(t), p) for t, p in LEXIQUE_JURIDIQUE.items()}


def scores(texte: str, poids_min: int = 1) -> tuple[int, int]:
    """Score pondéré fiscal et juridique d'un texte normalisé."""
    f = sum(p * len(m.findall(texte)) for m, p in _MOTIFS_F.values() if p >= poids_min)
    j = sum(p * len(m.findall(texte)) for m, p in _MOTIFS_J.values() if p >= poids_min)
    return f, j


def lire_pdf(chemin: Path, pages: int) -> str | None:
    """Texte des premières pages ; None si le fichier est absent ou illisible (scan sans OCR)."""
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("pypdf manquant : pip install pypdf")
    if not chemin.is_file():
        return None
    try:
        lecteur = PdfReader(str(chemin))
        texte = " ".join((p.extract_text() or "") for p in lecteur.pages[:pages])
    except Exception:
        return None
    return texte if len(texte.strip()) > 200 else None


# --------------------------------------------------------------------------------------
# Règles
# --------------------------------------------------------------------------------------
def classer_ligne(ligne: pd.Series, pdf_root: Path | None) -> tuple[str, str, str]:
    """Retourne (type_corpus, regle_appliquee, a_verifier)."""
    type_doc = str(ligne.get("type", "")).strip().lower()
    domaine = str(ligne.get("domaine", "")).strip().lower()
    source = str(ligne.get("fichier_source", ""))
    dossier = source.replace("\\", "/").split("/")[0].strip().lower()
    chemin_norm = normaliser(source)

    # R1 - métadonnées fortes
    if type_doc in TYPES_FISCAUX:
        return FISCAL, f"R1 type = {type_doc}", "non"
    if type_doc in TYPES_JURIDIQUES:
        return JURIDIQUE, f"R1 type = {type_doc}", "non"
    if dossier in DOSSIERS_FISCAUX:
        return FISCAL, f"R1 dossier = {dossier}", "non"
    if domaine in DOMAINES_FISCAUX:
        return FISCAL, f"R1 domaine = {domaine}", "non"
    if domaine in DOMAINES_JURIDIQUES:
        return JURIDIQUE, f"R1 domaine = {domaine}", "non"

    # R2 - familles mixtes connues (les codes sont jugés sur leur titre en R3)
    for famille in FAMILLES_MIXTES:
        if famille in chemin_norm and type_doc != "code":
            return MIXTE, f"R2 famille mixte : {famille}", "non"

    # R3 - mots-clés forts du titre et du chemin (poids >= 2 pour éviter les mots trop génériques)
    chemin_sans_ext = re.sub(r"\.pdf$", "", source, flags=re.I).replace("/", " ").replace("\\", " ")
    f, j = scores(normaliser(f"{ligne.get('titre', '')} {chemin_sans_ext}"), poids_min=2)
    if f and j:
        return MIXTE, f"R3 titre (fiscal={f}, juridique={j})", "non"
    if f:
        return FISCAL, f"R3 titre (fiscal={f})", "non"
    if j:
        return JURIDIQUE, f"R3 titre (juridique={j})", "non"

    # R4 - contenu du PDF
    if pdf_root is not None:
        texte = lire_pdf(pdf_root / source, PAGES_A_LIRE)
        if texte is None:
            return MIXTE, "R5 repli : PDF introuvable ou illisible (scan ?)", "oui"
        f, j = scores(normaliser(texte))
        total = f + j
        if total < SCORE_MINIMUM:
            return MIXTE, f"R5 repli : contenu peu concluant (fiscal={f}, juridique={j})", "oui"
        part_f = f / total
        if part_f >= PART_DOMINANTE:
            return FISCAL, f"R4 contenu (fiscal={f}, juridique={j})", "non"
        if part_f <= 1 - PART_DOMINANTE:
            return JURIDIQUE, f"R4 contenu (fiscal={f}, juridique={j})", "non"
        return MIXTE, f"R4 contenu équilibré (fiscal={f}, juridique={j})", "non"

    # R5 - repli
    return MIXTE, "R5 repli : aucun indice (PDF non lus)", "oui"


def appliquer_coherence(df: pd.DataFrame) -> None:
    """R6 : versions d'un même texte (type + numéro + date) -> même corpus."""
    cle = df["type"].astype(str).str.lower() + "|" + df["numero"].astype(str) + "|" + df["date_texte"].astype(str)
    valide = df["numero"].notna() & df["date_texte"].notna()
    for _, groupe in df[valide].groupby(cle[valide]):
        if len(groupe) < 2 or groupe["type_corpus"].nunique() == 1:
            continue
        rang = groupe["regle_appliquee"].str[:2].map(PRIORITE).fillna(9)
        meilleurs = groupe[rang == rang.min()]
        valeurs = meilleurs["type_corpus"].unique()
        if len(valeurs) == 1:
            valeur, verifier = valeurs[0], "non"
        else:                                   # conflit entre règles de même force
            valeur, verifier = MIXTE, "oui"
        ref = ", ".join(meilleurs["id"].astype(str))
        for idx in groupe.index:
            if df.at[idx, "type_corpus"] != valeur or verifier == "oui":
                df.at[idx, "regle_appliquee"] = (f"R6 cohérence avec {ref} "
                                                 f"(avant : {df.at[idx, 'regle_appliquee']})")
                df.at[idx, "type_corpus"] = valeur
                df.at[idx, "a_verifier"] = verifier


# --------------------------------------------------------------------------------------
# Écriture : on recopie le classeur d'origine et on ajoute les colonnes à la fin
# --------------------------------------------------------------------------------------
NOUVELLES_COLONNES = ["type_corpus", "regle_appliquee", "a_verifier"]


def ecrire(source: Path, sortie: Path, feuille: str, df: pd.DataFrame) -> None:
    wb = load_workbook(source)
    ws = wb[feuille]
    entetes = [c.value for c in ws[1]]
    modele = ws.cell(row=1, column=len([e for e in entetes if e is not None]))
    for nom in NOUVELLES_COLONNES:
        col = entetes.index(nom) + 1 if nom in entetes else ws.max_column + 1
        entete = ws.cell(row=1, column=col, value=nom)
        entete._style = modele._style
        for i, valeur in enumerate(df[nom], start=2):
            ws.cell(row=i, column=col, value=valeur)
        ws.column_dimensions[get_column_letter(col)].width = {"type_corpus": 20, "a_verifier": 12}.get(nom, 55)
        entetes = [c.value for c in ws[1]]
    wb.save(sortie)


def main() -> None:
    parser = argparse.ArgumentParser(description="Classe chaque document de l'inventaire par corpus.")
    parser.add_argument("inventaire", type=Path, help="fichier Excel de l'inventaire")
    parser.add_argument("--pdf-root", type=Path, default=None,
                        help="dossier racine des PDF (préfixe de la colonne fichier_source)")
    parser.add_argument("--feuille", default="inventaire")
    parser.add_argument("--sortie", type=Path, default=None)
    args = parser.parse_args()

    if args.pdf_root is not None and not args.pdf_root.is_dir():
        sys.exit(f"Dossier introuvable : {args.pdf_root}")
    sortie = args.sortie or args.inventaire.with_name(args.inventaire.stem + "_corpus.xlsx")

    df = pd.read_excel(args.inventaire, sheet_name=args.feuille)
    resultats = [classer_ligne(l, args.pdf_root) for _, l in df.iterrows()]
    df["type_corpus"], df["regle_appliquee"], df["a_verifier"] = zip(*resultats)
    appliquer_coherence(df)
    ecrire(args.inventaire, sortie, args.feuille, df)

    # Résumé
    n = len(df)
    print(f"\n{n} documents classés -> {sortie}\n")
    for valeur, nb in df["type_corpus"].value_counts().items():
        print(f"  {valeur:<22} {nb:>4}  ({nb / n:.0%})")
    print("\nRègles utilisées :")
    for regle, nb in Counter(df["regle_appliquee"].str[:2]).most_common():
        print(f"  {regle}  {nb:>4}")
    print(f"\nÀ vérifier : {(df['a_verifier'] == 'oui').sum()}")
    part_mixte = (df["type_corpus"] == MIXTE).mean()
    if part_mixte > 0.15:
        print(f"\nAttention : {part_mixte:.0%} de documents mixtes (> 15 %). "
              "Pensez à resserrer PART_DOMINANTE ou SCORE_MINIMUM.")


if __name__ == "__main__":
    main()
