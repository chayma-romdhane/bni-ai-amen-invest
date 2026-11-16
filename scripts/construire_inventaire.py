"""
BNI-AI — Étape 1 : construction automatique de inventaire.csv

Parcourt ressources/, et pour chaque PDF :
  - récupère l'URL officielle quand elle existe (index.csv des scrapers CMF et finances.gov.tn)
  - déduit type / numéro / date / autorité / domaine depuis le titre ou le nom du fichier
  - détecte la langue et les PDF scannés (texte non sélectionnable)
  - repère les doublons exacts (même empreinte SHA-256)
  - propose un nom stable <type>_<numero>_<date>_<langue>.pdf et un dossier cible

Les fichiers de ressources/ ne sont JAMAIS modifiés ni déplacés.
Option --copier : copie les fichiers (hors doublons) vers corpus/<dossier_cible>/<nom_stable>.

Usage :
    pip install pypdf
    python construire_inventaire.py            # génère inventaire.csv
    python construire_inventaire.py --copier   # + copie renommée vers corpus/
"""
import argparse, csv, os, datetime as dt, hashlib, logging, re, shutil, unicodedata
from pathlib import Path

from pypdf import PdfReader

logging.getLogger("pypdf").setLevel(logging.ERROR)

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
RESSOURCES = RACINE / "ressources"
SORTIE = ICI / "inventaire.csv"
CORPUS = RACINE / "corpus"
PILOTE = ICI / "corpus_pilote.txt"
CORRECTIONS = ICI / "corrections_manuelles.csv"

MOIS = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
        "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12}

COLONNES = ["id", "fichier_source", "nom_stable", "dossier_cible", "titre", "type", "numero",
            "date_texte", "autorite", "domaine", "langue", "nature", "statut_connu", "url_officielle",
            "date_collecte", "pages", "scanne", "doublon_de", "taille_ko",
            "sha256", "remarques", "pilote"]



def lp(p):
    """Chemin compatible Windows > 260 caractères."""
    p = str(Path(p).resolve())
    return "\\\\?\\" + p if os.name == "nt" and not p.startswith("\\\\?\\") else p


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def slug(s, n=40):
    s = re.sub(r"[^a-z0-9]+", "-", sans_accents(s).lower()).strip("-")
    return s[:n].strip("-") or "sans-titre"


# ---------------------------------------------------------------- index des scrapers
def charger_index():
    """Retourne {chemin relatif à ressources/ (minuscule, '/') : infos}."""
    idx = {}
    f = RESSOURCES / "CMF/cmf_textes_reference/index.csv"
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        cle = ("CMF/" + r["fichier"].replace("\\", "/")).lower()
        idx[cle] = dict(url=r["url_fichier"], titre=r["titre"], description=r["description"],
                        langue=r["version"], categorie=r["categorie"])
    f = RESSOURCES / "loi finance/lois_finances/index.csv"
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        cle = ("loi finance/" + r["fichier"].replace("\\", "/")).lower()
        idx[cle] = dict(url=r["url_pdf"], titre="", description="", langue="",
                        categorie="Lois de finances")
    return idx


# ---------------------------------------------------------------- analyse PDF
def analyser_pdf(p):
    """pages, nb de caractères extraits (3 premières pages), ratio de lettres arabes."""
    try:
        rd = PdfReader(lp(p))
        pages = len(rd.pages)
        txt = ""
        for pg in rd.pages[:3]:
            try:
                txt += pg.extract_text() or ""
            except Exception:
                pass
    except Exception as e:
        return 0, 0, 0.0, f"PDF illisible ({type(e).__name__})"
    lettres = [c for c in txt if c.isalpha()]
    ar = sum(1 for c in lettres if "؀" <= c <= "ۿ" or "ﭐ" <= c <= "﻿")
    return pages, len(txt.strip()), (ar / len(lettres) if lettres else 0.0), ""


def sha256(p):
    h = hashlib.sha256()
    with open(lp(p), "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- métadonnées depuis le titre
RE_DATE = re.compile(r"(\d{1,2})(?:er)?\s*(?:[-/.]\s*(\d{1,2})\s*[-/.]\s*|\s+([a-zéèêûôà]+)\s+)(\d{4})", re.I)


def extraire_date(t):
    for m in RE_DATE.finditer(t):
        j, mois_num, mois_nom, a = m.groups()
        mo = int(mois_num) if mois_num else MOIS.get(sans_accents(mois_nom or "").lower())
        if mo and 1 <= int(j) <= 31 and 1 <= mo <= 12:
            return f"{a}-{mo:02d}-{int(j):02d}"
    return ""


def extraire_numero(t):
    m = re.search(r"n\s*[°o]\s*(\d{2,4}\s*[-_]\s*\d{1,4}|\d{1,3})\b", t, re.I) \
        or re.search(r"\b((?:19|20)\d{2}|\d{2})\s*[-_]\s*(\d{1,4})\b(?!\s*[-/]\s*\d)", t)
    if not m:
        return ""
    num = m.group(1) if m.lastindex == 1 else f"{m.group(1)}-{m.group(2)}"
    num = re.sub(r"\s*[-_]\s*", "-", num.strip())
    return str(int(num)) if num.isdigit() else num


def classer(titre, chemin):
    """(type, slug_type, autorite) depuis le titre + le chemin."""
    t = sans_accents(titre).lower()
    c = sans_accents(chemin).lower()
    if c.startswith("loi finance/"):
        if re.search(r"rapport|annexe|presentation|resume|circulaire|equilibre|axes|projet|dette|"
                     r"تقرير|مشروع", titre, re.I):
            return "document budgétaire", "doc-budget", "Ministère des Finances"
        return "loi de finances", "lf", "Parlement"
    if c.startswith("regles de fonctionnement/") or "livret tunisie clearing" in t or "facturation de tunisie" in t:
        return "règle de fonctionnement TCL", "regle-tcl", "Tunisie Clearing"
    if "decision generale" in t:
        return "décision générale CMF", "dg-cmf", "CMF"
    if "commission tunisienne des analyses" in t:
        return "décision CTAF", "dec-ctaf", "CTAF"
    if "circulaire" in t and "bct" in t or "banque centrale" in t:
        return "circulaire BCT", "circ-bct", "BCT"
    if re.search(r"reglement(s)? (general|de parquet)", t) and "bourse" in t:
        return "règlement BVMT", "reg-bvmt", "BVMT"
    if t.startswith("reglement") or "reglement du conseil du marche" in t or "reglement du cmf" in t:
        return "règlement CMF", "reg-cmf", "CMF"
    if re.match(r"(extrait de la |article.* de la )?loi", t):
        return "loi", "loi", "Parlement"
    if "decret" in t:
        return "décret", "decret", "Gouvernement"
    if "arrete" in t:
        return "arrêté", "arrete", "Ministère des Finances"
    if t.startswith("code") or "code " in t[:12]:
        return "code", "code", "Parlement"
    if "guide" in t or "cahier des charges" in t or "modele" in t or "cadre conceptuel" in t \
            or "tableaux" in t or "traitement fiscal" in t:
        return "document d'application", "doc", "CMF" if c.startswith("cmf/") else "inconnu"
    if t.startswith("statut"):
        return "décret", "decret", "Gouvernement"
    return "autre", "autre", "inconnu"


DOMAINES = [  # (motif dans chemin/catégorie, domaine, dossier_cible)
    (r"blanch|terroris", "LAB-FT", "LAB-FT"),
    (r"avantages fiscaux|loi finance|fiscal|redevances|facturation", "fiscal", "Fiscal"),
    (r"regles de fonctionnement|livret tunisie clearing|depositaire central|dematerialisation|loi dct",
     "post-marché / dépositaire", "TunisieClearing"),
    (r"loi dinvestissement|loi sur l'investissement|^autres/|participation etrangere|capital investissement|"
     r"partenariat|procedures collectives", "investissement", "JORT"),
    (r"code_assurance", "assurance", "JORT"),
    (r"", "marché financier", "CMF"),
]


def domaine_et_dossier(chemin, categorie, type_, autorite):
    c = sans_accents(chemin + " " + categorie).lower()
    for motif, dom, dossier in DOMAINES:
        if re.search(motif, c):
            break
    # le dossier cible suit l'autorité pour les textes CMF/BVMT/TCL, sinon le domaine
    if autorite in ("CMF", "CTAF") and dossier not in ("LAB-FT",):
        dossier = "CMF"
    elif autorite == "BVMT":
        dossier = "BVMT"
    elif autorite == "Tunisie Clearing":
        dossier = "TunisieClearing"
    elif autorite == "BCT":
        dossier = "BCT"
    elif dossier == "CMF" and autorite in ("Parlement", "Gouvernement", "Ministère des Finances"):
        dossier = "JORT"
    return dom, dossier


VIDES = {"reg", "reglement", "reglements", "du", "de", "des", "la", "le", "les", "l", "a", "au", "aux", "et",
         "cmf", "conseil", "marche", "financier", "relatif", "relative", "fr", "ar", "version", "arabe",
         "code", "arrete", "ministre", "finances", "final", "vf", "pdf", "en", "d", "sur", "portant"}


def sujet(titre, url):
    """Mots distinctifs d'un texte sans numéro (pour le nom stable)."""
    def mots(s):
        return [m for m in re.split(r"[^a-z0-9]+", sans_accents(s).lower())
                if m and m not in VIDES and not re.fullmatch(r"v?\d{4}|\d{1,2}", m)]
    m = mots(titre)
    if "ancien" in url.lower():
        m = ["ancien"] + m
    if len(m) < 2 and url:            # titre générique : on prend le nom du fichier officiel
        m = mots(Path(url).stem) or m
    return "-".join(m[:4]) or "sans-titre"


def remarques_titre(titre):
    t = sans_accents(titre).lower()
    r = []
    if "extrait" in t or re.match(r"articles? ", t):
        r.append("texte partiel (extrait)")
    if "modifi" in t:
        r.append("mention de modification dans le titre")
    if "ancien" in t:
        r.append("ancienne version (probablement remplacée)")
    if re.search(r"v20\d\d|version", t):
        r.append("version consolidée/datée")
    return r


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--copier", action="store_true", help="copier vers corpus/ avec les noms stables")
    args = ap.parse_args()

    idx = charger_index()
    pilotes = set()
    if PILOTE.exists():
        pilotes = {l.strip().replace("\\", "/").lower() for l in PILOTE.read_text(encoding="utf-8").splitlines()
                   if l.strip() and not l.startswith("#")}

    lignes, vus_hash, noms = [], {}, {}
    for i, p in enumerate(sorted(RESSOURCES.rglob("*.pdf")), 1):
        rel = p.relative_to(RESSOURCES).as_posix()
        info = idx.get(rel.lower(), {})
        titre = info.get("titre") or p.stem
        if info.get("description") and len(titre) < 25:
            titre = info["description"]
        titre = re.sub(r"\s*-\s*version arabe$", "", titre).strip()

        pages, nb_car, ratio_ar, err = analyser_pdf(p)
        scanne = "oui" if pages and nb_car < 100 * min(pages, 3) * 0.5 else "non"
        if info.get("langue"):
            langue = info["langue"]
        elif "version arabe" in p.stem.lower() or re.search(r"[؀-ۿ]", p.stem) or ratio_ar > 0.5:
            langue = "ar"
        elif scanne == "oui":
            langue = "à vérifier"
        else:
            langue = "fr"
        if "version arabe" in p.stem.lower():
            langue = "ar"

        type_, stype, autorite = classer(titre, rel)
        numero = extraire_numero(titre) if stype not in ("regle-tcl", "doc-budget") else ""
        date_t = extraire_date(titre)
        if stype in ("lf", "doc-budget") and not date_t:
            m = re.search(r"(20\d\d|19\d\d)", p.stem)
            date_t = m.group(1) if m else ""
        domaine, dossier = domaine_et_dossier(rel, info.get("categorie", ""), type_, autorite)

        h = sha256(p)
        doublon = vus_hash.get(h, "")
        vus_hash.setdefault(h, rel)

        lg = {"fr": "fr", "ar": "ar"}.get(langue, "xx")
        base = "_".join(x for x in [stype, numero or sujet(titre, info.get("url", "")), date_t, lg] if x)
        nom, k, variante = base, 2, ""
        while nom in noms and noms[nom][0] != h:
            variante = variante or noms[nom][1]
            nom, k = f"{base}-{k}", k + 1
        noms.setdefault(nom, (h, rel))

        if doublon:   # un doublon hérite de la langue de l'original
            langue = next((l["langue"] for l in lignes if l["fichier_source"] == doublon), langue)
        url = info.get("url", "")
        rq = remarques_titre(titre)
        if err:
            rq.append(err)
        if variante and not doublon:
            rq.append(f"même texte que {variante} mais fichier différent (autre version ?)")
        if stype == "doc-budget":
            rq.append("document budgétaire non normatif (rapport/annexe/projet)")
        if not url:
            rq.append("URL à retrouver")
        if "annee" not in info and rel.lower().startswith("loi finance/"):
            pass
        nature = "normatif" if stype not in ("doc-budget", "doc") else "non normatif"

        lignes.append(dict(
            id=f"D{i:04d}", fichier_source=rel, nom_stable=nom + ".pdf", dossier_cible=dossier,
            titre=titre, type=type_, numero=numero, date_texte=date_t, autorite=autorite,
            domaine=domaine, langue=langue, nature=nature, statut_connu="inconnu",
            url_officielle=url,
            date_collecte=dt.date.fromtimestamp(os.stat(lp(p)).st_mtime).isoformat(),
            pages=pages, scanne=scanne,
            doublon_de=doublon, taille_ko=round(os.stat(lp(p)).st_size / 1024),
            sha256=h[:16], remarques="; ".join(rq),
            pilote="oui" if rel.lower() in pilotes else "non"))

    # contrôle : version FR et AR du même texte avec un nombre de pages très différent
    par_base = {}
    for l in lignes:
        if not l["doublon_de"]:
            par_base.setdefault(re.sub(r"_(fr|ar|xx)(-\d+)?\.pdf$", "", l["nom_stable"]), []).append(l)
    for grp in par_base.values():
        fr = [l for l in grp if l["langue"] == "fr"]
        ar = [l for l in grp if l["langue"] == "ar"]
        if fr and ar:
            pf, pa = int(fr[0]["pages"] or 0), int(ar[0]["pages"] or 0)
            if min(pf, pa) * 4 < max(pf, pa):
                petit = fr[0] if pf < pa else ar[0]
                petit["remarques"] = "; ".join(x for x in [petit["remarques"],
                    f"fichier incomplet ? ({pf} p. FR / {pa} p. AR)"] if x)

    # corrections manuelles (statut vérifié, URL retrouvée...) : prioritaires sur l'automatique
    if CORRECTIONS.exists():
        corr = {r["fichier_source"].replace("\\", "/").lower(): r
                for r in csv.DictReader(open(CORRECTIONS, encoding="utf-8-sig"), delimiter=";")}
        for l in lignes:
            for col, val in corr.get(l["fichier_source"].lower(), {}).items():
                if col != "fichier_source" and val and col in l:
                    l[col] = val
            if l["url_officielle"]:   # URL retrouvée : on retire la remarque devenue fausse
                l["remarques"] = "; ".join(x for x in l["remarques"].split("; ")
                                           if x and x != "URL à retrouver")

    with open(SORTIE, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        w.writeheader()
        w.writerows(lignes)

    # résumé
    from collections import Counter
    n = len(lignes)
    print(f"{n} PDF inventoriés -> {SORTIE.name}")
    print(" avec URL officielle :", sum(1 for l in lignes if l["url_officielle"]))
    print(" doublons exacts     :", sum(1 for l in lignes if l["doublon_de"]))
    print(" scannés             :", sum(1 for l in lignes if l["scanne"] == "oui"))
    print(" pilotes             :", sum(1 for l in lignes if l["pilote"] == "oui"))
    for col in ("dossier_cible", "langue", "type", "nature"):
        print(f" {col}:", dict(Counter(l[col] for l in lignes).most_common()))

    if args.copier:
        for l in lignes:
            if l["doublon_de"]:
                continue
            dst = CORPUS / l["dossier_cible"] / l["nom_stable"]
            os.makedirs(lp(dst.parent), exist_ok=True)
            shutil.copy2(lp(RESSOURCES / l["fichier_source"]), lp(dst))
        print("Copie terminée ->", CORPUS)


if __name__ == "__main__":
    main()