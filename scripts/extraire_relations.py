"""
BNI-AI — Étape 1 bis : relations candidates entre textes (modifie / abroge / complète / applique)

Ce que fait le script
  - lit inventaire.csv (pour les id et les numéros) puis ouvre directement les PDF locaux du dossier
    ressources, sans dépendre des URL ; il ne garde que les PDF exploitables : texte sélectionnable
    (pas scanné) et pas un doublon exact ;
  - ouvre chaque PDF, repère les phrases du dispositif du type « Sont abrogées les dispositions
    de la loi n° … » ou « Les articles … de la loi n° … sont modifiés comme suit » ;
  - écrit relations_candidates.csv : une ligne par relation proposée, avec la phrase d'origine
    et sa page, pour vérification.

Ce que le script NE fait PAS
  - il n'écrit rien dans la base ; sans --maj-inventaire il ne touche à aucun fichier existant.
    Avec --maj-inventaire, il remplit dans inventaire.csv le statut_connu des textes CITÉS
    (abrogé / modifié) tant qu'il valait « inconnu », ajoute les colonnes `relations` et `statut_auto`
    (oui = déduit automatiquement, à valider) et ne remplace JAMAIS un statut saisi à la main ;
  - il ne dit rien des textes scannés, des doublons exacts, ni de ceux qui ne citent aucun autre texte ;
  - un texte indique ce QU'IL modifie, pas s'il a lui-même été modifié depuis : « aucune relation
    trouvée » ne veut donc PAS dire « en vigueur » (le statut reste « inconnu ») ;
  - les visas (« Vu la loi n° … ») et les formules « telle que modifiée par … » sont ignorés.

Limites connues
  - Français : règles testées sur des phrases types de lois et de décrets tunisiens.
  - Arabe : règles de base, confiance toujours « faible » ; l'extraction du texte arabe par pypdf
    est parfois dans le désordre. À vérifier sur vos vrais PDF avant de s'y fier.
  - Les PDF scannés sont ignorés (il faudrait un OCR).

Usage :
    pip install pypdf
    python extraire_relations.py                  # inventaire.csv à côté du script
    python extraire_relations.py --pilote         # seulement le corpus pilote
    python extraire_relations.py --seulement-url  # (facultatif) ignorer les fichiers sans URL officielle
    python extraire_relations.py --pilote --maj-inventaire   # écrire aussi le résultat dans inventaire.csv
    python extraire_relations.py --inventaire X.csv --ressources ../ressources --sortie Y.csv
"""
import argparse
import csv
import logging
import os
import re
import unicodedata
from bisect import bisect_right
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

logging.getLogger("pypdf").setLevel(logging.ERROR)

ICI = Path(__file__).resolve().parent
CHIFFRES_AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
SEPARATEURS = ".;:\n؛"


def lp(p):
    """Chemin compatible Windows > 260 caractères."""
    p = str(Path(p).resolve())
    return "\\\\?\\" + p if os.name == "nt" and not p.startswith("\\\\?\\") else p


def normaliser(t):
    t = unicodedata.normalize("NFKC", t).translate(CHIFFRES_AR)
    t = re.sub(r"[ً-ٟـ]", "", t)      # voyelles brèves et tatweel arabes
    t = re.sub("[أإآ]", "ا", t)                      # formes de l'alif
    t = t.replace(" ", " ").replace("’", "'")
    t = re.sub(r"\b([Aa])rt\.", r"\1rt", t)          # « art. 5 » ne termine pas une phrase
    t = re.sub(r"\b([Aa])l\.", r"\1l", t)
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    t = re.sub(r" ?\n ?", "\n", t)                                  # espaces autour des sauts de ligne
    t = re.sub(r"(?<=\d)-\n(?=\d)", "-", t)                         # « 2003-⏎75 » -> « 2003-75 »
    t = re.sub(r"(?<=[A-Za-zÀ-ÿ])-\n(?=[a-zà-ÿ])", "", t)          # césure en fin de ligne
    # Un saut de ligne au milieu d'une phrase (retour à la ligne du PDF) n'est pas une fin de phrase.
    # On le garde seulement après . ; : ou avant « Article n », « Vu », un titre de section.
    return re.sub(r"(?<![.;:])\n(?!(?:Article\s+(?:premier|1er|\d)|Vu\b|Chapitre\b|Titre\b|Section\b"
                  r"|الفصل\s+(?:الاول|\d)))", " ", t)


def texte_du_pdf(chemin):
    """Texte normalisé de tout le PDF (les phrases peuvent traverser les pages) + début de chaque page."""
    texte, debuts = "", []
    for no, pg in enumerate(PdfReader(lp(chemin)).pages, 1):
        try:
            t = normaliser(pg.extract_text() or "")
        except Exception:
            continue
        if not t.strip():
            continue
        if texte:
            texte += "\n" if texte.rstrip()[-1:] in ".;:" else " "
        debuts.append((len(texte), no))
        texte += t
    return texte, debuts


# ---------------------------------------------------------------- citations de textes
RE_CITE_FR = re.compile(
    r"\b(?P<genre>loi organique|loi|décret[- ]loi|décret gouvernemental|décret)\s+"
    r"(?:n\s*[°º]|no\.?)\s*(?P<annee>\d{2,4})\s*[-–_]\s*(?P<seq>\d{1,4})\b", re.I)
RE_CITE_DG = re.compile(
    r"\bdécisions? générales? (?:du (?:CMF|Conseil du Marché Financier) )?"
    r"(?:n\s*[°º]|no\.?)\s*(?P<num>\d{1,3})\b", re.I)
_GENRES_AR = r"(?P<genre>القانون الاساسي|القانون|الامر الحكومي|الامر|المرسوم)"
RE_CITE_AR = re.compile(_GENRES_AR + r"\s+عدد\s+(?P<seq>\d{1,4})\s+لسنة\s+(?P<annee>\d{4})")
RE_CITE_AR_INV = re.compile(r"(?P<annee>\d{4})\s+لسنة\s+(?P<seq>\d{1,4})\s+عدد\s+" + _GENRES_AR)


def cle_texte(annee, seq):
    """('94', '117') -> '1994-117' ; ('2006', '795') -> '2006-795'."""
    a = int(annee)
    if a < 100:
        a += 1900 if a >= 50 else 2000
    return f"{a}-{int(seq)}"


def citations(page, ar):
    """[(début, fin, famille, clé, texte_cité)] triées par position."""
    out = []
    if ar:
        for rx in (RE_CITE_AR, RE_CITE_AR_INV):
            for m in rx.finditer(page):
                fam = "loi" if m["genre"].startswith("القانون") else "décret"
                out.append((m.start(), m.end(), fam, cle_texte(m["annee"], m["seq"]), m.group(0)))
    else:
        for m in RE_CITE_FR.finditer(page):
            fam = "loi" if m["genre"].lower().startswith("loi") else "décret"
            out.append((m.start(), m.end(), fam, cle_texte(m["annee"], m["seq"]), m.group(0)))
        for m in RE_CITE_DG.finditer(page):
            out.append((m.start(), m.end(), "dg", str(int(m["num"])), m.group(0)))
    return sorted(out)


# ---------------------------------------------------------------- interprétation de la phrase
VISA_FR = re.compile(r"\bvu\b", re.I)
# « modifié par », « ratifié par », « promulgué par »... : le texte qui suit décrit un AUTRE texte
PART = r"(?:modifi|compl[ée]t|abrog|remplac|ajout|insér|cré[ée]|rectifi|ratifi|promulgu|publi|approuv|prorog)"
PAR = re.compile(rf"\b{PART}\w*(?:\s+et\s+\w+)?\s+par\s+(?!(?:le|la|les)\s+pr[ée]sent)", re.I)
# annotation d'une version consolidée : « Article 242 (Abrogé par l'art 5 de la loi n° … ) »
ANNOT = re.compile(rf"(?:\(\s*(?:[^()\n]{{0,40}}?\s)?|^\s*)(?P<v>{PART})\w*(?:\s+et\s+\w+)?\s+par\s+"
                   rf"(?!(?:le|la|les)\s+pr[ée]sent)[^()]*$", re.I)
# en-tête d'une version consolidée : « Telle que modifiée par la loi n° …, la loi n° … »
ENTETE = re.compile(r"\btel(?:le)?s?\s+que\s+(?:modifi|compl[ée]t)\w*(?:\s+et\s+\w+)?\s+par\b", re.I)
PORTANT_APPL = re.compile(r"\b(?:portant|pris(?:e)?\s+pour|relatif(?:ve)?s?\s+à)\s+l?'?\s*application\s+(?:de\s+la|du|des?)\s*$", re.I)
TITRE_AUTRE = re.compile(r"(?:loi|décret[- ]loi|décret)\s+n\s*[°º]\s*(\d{2,4})\s*[-–]\s*(\d{1,4})\b[^.;:]{0,160}?"
                         r"\b(?:modifiant|abrogeant|complétant|portant\s+(?:modification|abrogation|complément))\b", re.I)
ART_DEBUT = re.compile(r"\bArt(?:icle)?\s+(?:\d+(?:\s*(?:bis|ter|quater|quinquies|sexies|septies|octies|nonies|decies))?"
                       r"|premier|1er)(?:\s*\([^)]{1,20}\))?\s*[-–—]\s")
MARQUE_LISTE = re.compile(r"(?<![\w/])\d{1,2}\s*[-)]\s+(?=[A-Za-zÀ-ÿ«\"])")
BULLET = re.compile(r"^\s*(?:[-–•·]|\d{1,2}\s*[-)]|[a-z]\s*\))\s")
ABROG_FR = re.compile(r"\babrog\w*", re.I)
MODIF_FR = re.compile(r"\b(?:modifi\w*|remplac\w*|ajout\w*|insér(?:é|ée|és|ées|er)\b)", re.I)
COMPL_FR = re.compile(r"\bcompl[ée]t\w*", re.I)
APPL_FR = re.compile(r"\ben application\b|\bpour l'application\b|\ben vue de l'application\b", re.I)
APRES_FR = re.compile(r"\b(?:est|sont)\s+(abrog|modifi|compl[ée]t|remplac)\w*", re.I)
REMPL_APRES_FR = re.compile(r"\bet\s+(?:sont\s+|est\s+)?remplac\w*\s+par\b", re.I)   # « … et remplacées par … »
_NUM = (r"(?:\d+(?:\s*(?:bis|ter|quater|quinquies|sexies|septies|octies|nonies|decies))?(?:\s*\([a-zé]{2,10}\))?"
        r"|premier|1er)")
_LISTE = _NUM + r"(?:\s*(?:,|;|et|à|au|ou)\s*" + _NUM + r")*"
ART_FR = re.compile(rf"(?:\barticles?|\bart)\s+(?P<art>{_LISTE})\s*(?:\([^)]{{0,40}}\)\s*)?(?:de la|de l'|du|de ce|des)\s*$", re.I)
PART_FR = re.compile(r"\b(?:le|les|du|des|au|aux)\s+(?P<art>(?:titre|chapitre|section|sous-section|paragraphes?|alin[ée]as?|"
                     r"points?|tirets?|numéros?|annexes?)\s+[^.;:]{1,90}?)\s+(?:de la|du|de l'|des)\s*$", re.I)

VISA_AR = re.compile(r"الاطلاع|بمقتضى")
ABROG_AR = re.compile(r"يلغى|تلغى|الغي|الغيت|الغاء|يلغي|تلغي|ملغى|ملغاة")
MODIF_AR = re.compile(r"ينقح|تنقح|نقح|تنقيح|يعوض|تعوض|يضاف|تضاف")
COMPL_AR = re.compile(r"يتمم|تتمم|تتميم")
APPL_AR = re.compile(r"تطبيقا|لتطبيق|بتطبيق")
ART_AR = re.compile(r"(?:الفصل|الفصول)\s+(?P<art>[^.;:]{1,80}?)\s+من\s*$")


def _drapeaux_fr(texte, phrase_ap=""):
    m_ap = APRES_FR.search(phrase_ap[:150]) if phrase_ap else None
    suite = m_ap.group(1).lower() if m_ap else ""
    ab = bool(ABROG_FR.search(texte)) or suite.startswith("abrog")
    mo = (bool(MODIF_FR.search(texte)) or suite.startswith(("modifi", "remplac"))
          or bool(REMPL_APRES_FR.search(phrase_ap)))
    co = bool(COMPL_FR.search(texte)) or suite.startswith("compl")
    ap = bool(APPL_FR.search(texte))
    seul = bool(m_ap) and not (ABROG_FR.search(texte) or MODIF_FR.search(texte) or COMPL_FR.search(texte))
    return ab, mo, co, ap, seul


def _intro_liste(page, debut_phrase):
    """Phrase d'introduction d'une liste à puces (« Sont abrogés les textes suivants : - … ; - … »)."""
    deb = debut_phrase
    for _ in range(25):
        if deb <= 0 or not BULLET.match(page[deb:deb + 8]):
            return ""
        sep = page[deb - 1]
        k = max(page.rfind(c, 0, deb - 1) for c in SEPARATEURS)
        if sep == ":":
            return page[k + 1:deb - 1][-300:]
        if sep in ";.؛\n":
            deb = k + 1
            continue
        return ""
    return ""


def interpreter(page, debut, fin, ar, propre=None):
    """Relation exprimée autour d'une citation, ou None (visa, simple mention...).
    sens = « sortante » : le texte lu agit sur le texte cité ;
           « entrante » : le texte cité agit sur le texte lu (annotation d'une version consolidée)."""
    avant = page[max(0, debut - 600):debut]
    seps = [avant.rfind(c) for c in SEPARATEURS]
    if not ar:                                           # « Art 12 - », « 3) » : début de phrase
        seps += [m.end() - 1 for m in ART_DEBUT.finditer(avant)] + [m.end() - 1 for m in MARQUE_LISTE.finditer(avant)]
    coupe_long = max(seps)
    phrase_long = avant[coupe_long + 1:]
    phrase_av = phrase_long[-300:]
    apres = page[fin:fin + 200]
    coupes = [i for i in (apres.find(c) for c in SEPARATEURS) if i >= 0]
    phrase_ap = apres[:min(coupes)] if coupes else apres
    debut_phrase = debut - len(phrase_av)

    if (VISA_AR if ar else VISA_FR).search(phrase_av):
        return None                                      # visa : « Vu la loi n° … »

    if not ar:
        # -- annotation de version consolidée : le texte cité a modifié / abrogé CE texte
        m_an = ANNOT.search(phrase_av)
        if m_an:
            v = m_an["v"].lower()
            typ = "abroge_partiellement" if v.startswith("abrog") else "modifie"
            return dict(type=typ, articles="", confiance="haute", sens="entrante",
                        extrait=" ".join(page[max(0, debut - 120):fin + 60].split())[:350])
        # -- en-tête « Telle que modifiée par … » en début de document
        m_en = ENTETE.search(phrase_long)
        if m_en:
            prefixe = phrase_long[:m_en.start()]
            titre_propre = bool(propre) and len(prefixe) < 250 and any(
                cle_texte(c["annee"], c["seq"]) == propre[1] for c in RE_CITE_FR.finditer(prefixe))
            # en-tête : « Telle que modifiée par … » ouvre la phrase, ou suit le titre du texte lui-même
            if debut < 4000 and (len(prefixe.strip()) <= 12 or titre_propre):
                return dict(type="modifie", articles="", confiance="moyenne", sens="entrante",
                            extrait=" ".join(page[max(0, debut - 120):fin + 60].split())[:350])
            return None
        # -- le texte cité décrit un autre texte (« modifié par », « ratifié par », « portant application de la »)
        if PAR.search(phrase_av) or PORTANT_APPL.search(phrase_av):
            return None
        # -- titre d'un AUTRE texte collé dans le même PDF (« Loi n° 2012-25 …, modifiant … de la loi n° 2012-1 »)
        mt = None
        for mt in TITRE_AUTRE.finditer(phrase_av):
            pass
        if mt and propre and cle_texte(mt.group(1), mt.group(2)) != propre[1]:
            return None

    if ar:
        ab, mo = bool(ABROG_AR.search(phrase_av)), bool(MODIF_AR.search(phrase_av))
        co, ap = bool(COMPL_AR.search(phrase_av)), bool(APPL_AR.search(phrase_av))
        m_art, apres_seul, liste = ART_AR.search(phrase_av), False, False
    else:
        ab, mo, co, ap, apres_seul = _drapeaux_fr(phrase_av, phrase_ap)
        liste = False
        if not (ab or mo or co or ap or apres_seul):
            intro = _intro_liste(page, debut_phrase)
            if intro and not VISA_FR.search(intro):
                ab, mo, co, ap, _ = _drapeaux_fr(intro)
                liste = True
        m_art = ART_FR.search(phrase_av) or PART_FR.search(phrase_av)

    articles = " ".join(m_art["art"].split()) if m_art else ""
    if ab and not (mo and articles):
        typ = "abroge_partiellement" if articles else "abroge"
    elif mo:
        typ = "modifie"
    elif co:
        typ = "complete"
    elif ap:
        typ = "applique"
    else:
        return None

    if ar:
        confiance = "faible"
    elif typ == "applique" or apres_seul or liste:
        confiance = "moyenne"
    else:
        confiance = "haute"
    extrait = " ".join(page[debut_phrase:fin + len(phrase_ap)].split())[:350]
    return dict(type=typ, articles=articles, confiance=confiance, extrait=extrait, sens="sortante")


RANG = {"faible": 0, "moyenne": 1, "haute": 2}


def analyser_pdf(chemin, ar, propre=None):
    """[{type, fam, cle, brut, articles, confiance, extrait, pages}] pour un PDF."""
    trouvees = {}
    texte, debuts = texte_du_pdf(chemin)
    starts = [d for d, _ in debuts]
    for debut, fin, fam, cle, brut in citations(texte, ar):
        r = interpreter(texte, debut, fin, ar, propre)
        if not r:
            continue
        no = debuts[bisect_right(starts, debut) - 1][1]
        k = (r["sens"], r["type"], fam, cle)
        if k not in trouvees:
            trouvees[k] = dict(r, fam=fam, cle=cle, brut=" ".join(brut.split()), pages=[no])
            continue
        t = trouvees[k]
        if no not in t["pages"]:
            t["pages"].append(no)
        if RANG[r["confiance"]] > RANG[t["confiance"]]:
            t.update(confiance=r["confiance"], extrait=r["extrait"])
        if r["articles"] and r["articles"] not in t["articles"]:
            t["articles"] = (t["articles"] + " ; " + r["articles"]).strip(" ;")
    return list(trouvees.values())


# ---------------------------------------------------------------- inventaire
def famille_inventaire(type_):
    t = (type_ or "").lower()
    if t.startswith("décision générale"):
        return "dg"
    if t in ("loi", "loi organique", "loi de finances"):
        return "loi"
    if t.startswith("décret"):
        return "décret"
    return ""


def cle_inventaire(row):
    fam = famille_inventaire(row.get("type"))
    num = (row.get("numero") or "").strip()
    if fam == "dg" and num.isdigit():
        return fam, str(int(num))
    m = re.fullmatch(r"(\d{2,4})-(\d{1,4})", num)
    return (fam, cle_texte(*m.groups())) if fam and m else None


def charger_inventaire(chemin):
    brut = Path(chemin).read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        texte = brut.decode("cp1252")
        print("⚠ inventaire en Windows-1252 (enregistré depuis Excel) : les caractères arabes y sont "
              "perdus. Régénérez-le avec construire_inventaire.py.")
    return list(csv.DictReader(texte.splitlines(), delimiter=";"))


COLONNES = ["source_id", "source_fichier", "sens", "relation", "articles_cibles", "cible_cite", "cible_id",
            "cible_fichier", "pages", "confiance", "extrait", "a_valider"]


STATUT_DE = {"abroge": "abroge", "abroge_partiellement": "modifie", "modifie": "modifie"}
NOMS_FR = {"abroge": "abrogé par", "abroge_partiellement": "partiellement abrogé par", "modifie": "modifié par",
           "complete": "complété par", "applique": "appliqué par"}


def maj_inventaire(chemin, rows, relations):
    """Écrit le résultat dans l'inventaire : colonnes `relations` et `statut_auto` et, si statut_connu est
    encore « inconnu », le statut déduit. Un statut saisi à la main n'est JAMAIS écrasé ; les statuts
    posés par une exécution précédente (statut_auto = oui) sont recalculés."""
    for r in rows:                                        # on repart de zéro pour ce qui était automatique
        if r.get("statut_auto") == "oui":
            r["statut_connu"] = "inconnu"
    sortantes, entrantes, deduit = {}, {}, {}

    def noter(i, st):
        if st and (st == "abroge" or deduit.get(i) != "abroge"):
            deduit[i] = st

    for rel in relations:
        lu, typ = rel["source_id"], rel["relation"]
        ids = [c for c in rel["cible_id"].split("|") if c]
        art = f" art. {rel['articles_cibles']}" if rel["articles_cibles"] else ""
        sur = rel["confiance"] in ("haute", "moyenne")
        if rel["sens"] == "sortante":                     # le texte lu agit sur les textes cités
            for cid in ids:
                sortantes.setdefault(lu, []).append(f"{typ} {cid}{art}")
                entrantes.setdefault(cid, []).append(f"{NOMS_FR[typ]} {lu}{art}")
                if sur:
                    noter(cid, STATUT_DE.get(typ))
        else:                                             # le texte cité agit sur le texte lu (version consolidée)
            qui = "|".join(ids) or rel["cible_cite"]
            entrantes.setdefault(lu, []).append(f"{NOMS_FR[typ]} {qui}")
            for cid in ids:
                sortantes.setdefault(cid, []).append(f"{typ} {lu}")
            if sur:
                noter(lu, STATUT_DE.get(typ))
    # un texte et sa traduction / ses doublons partagent le même statut
    groupes = {}
    for r in rows:
        k = cle_inventaire(r)
        if k:
            groupes.setdefault(k, []).append(r["id"])
    for ids in groupes.values():
        st = next((deduit[i] for i in ids if i in deduit), None)
        for i in ids:
            if st and i not in deduit:
                deduit[i] = st
    conflits = 0
    for r in rows:
        i = r["id"]
        liste = list(dict.fromkeys(sortantes.get(i, []) + entrantes.get(i, [])))
        r["relations"] = " ; ".join(liste)
        r["statut_auto"] = ""
        if i in deduit:
            actuel = (r.get("statut_connu") or "").strip()
            if actuel in ("", "inconnu"):
                r["statut_connu"] = deduit[i]
                r["statut_auto"] = "oui"
            elif actuel != deduit[i]:
                conflits += 1
                r["statut_auto"] = f"conflit : le texte suggère {deduit[i]}"
    champs = list(rows[0].keys())
    for c in ("relations", "statut_auto"):
        if c not in champs:
            champs.append(c)
    chemin = Path(chemin)
    copie = chemin.with_name(chemin.stem + ".avant_relations.csv")
    if not copie.exists():                                # on ne remplace jamais la copie d'origine
        copie.write_bytes(chemin.read_bytes())
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=champs, delimiter=";")
        w.writeheader()
        w.writerows(rows)
    n = sum(1 for r in rows if r["statut_auto"] == "oui")
    print(f"inventaire mis à jour : {chemin.name} ({n} statuts déduits, {conflits} conflits avec un statut "
          f"manuel) — copie d'origine : {copie.name}")


def main():
    ap = argparse.ArgumentParser(description="Relations candidates entre textes (à valider).")
    ap.add_argument("--inventaire", default=str(ICI / "inventaire.csv"))
    ap.add_argument("--ressources", default=str(ICI.parent / "ressources"))
    ap.add_argument("--sortie", default=str(ICI / "relations_candidates.csv"))
    ap.add_argument("--pilote", action="store_true", help="seulement les fichiers pilote = oui")
    ap.add_argument("--seulement-url", action="store_true",
                    help="ne lire que les fichiers qui ont une URL officielle (par défaut : tous les PDF "
                         "présents dans le dossier ressources)")
    ap.add_argument("--arabe", action="store_true",
                    help="essayer aussi les PDF arabes (déconseillé : pypdf renverse souvent l'ordre des mots "
                         "et des chiffres ; utiliser plutôt la version française)")
    ap.add_argument("--tous", action="store_true", help=argparse.SUPPRESS)   # ancien nom, sans effet
    ap.add_argument("--maj-inventaire", action="store_true",
                    help="écrire le résultat dans l'inventaire lui-même (statut_connu + colonnes relations / "
                         "statut_auto) ; une copie .avant_relations.csv est faite avant")
    args = ap.parse_args()

    ressources = Path(args.ressources)
    rows = charger_inventaire(args.inventaire)
    index = {}
    for r in rows:
        k = cle_inventaire(r)
        if k:
            index.setdefault(k, []).append(r)

    stats = Counter()
    sorties, manquants = [], Counter()
    for r in rows:
        if args.pilote and r.get("pilote") != "oui":
            continue
        if r.get("doublon_de"):
            stats["ignorés : doublon exact"] += 1
            continue
        if r.get("scanne") == "oui":
            stats["ignorés : PDF scanné"] += 1
            continue
        if r.get("langue") == "ar" and not args.arabe:
            stats["ignorés : PDF arabe (--arabe pour essayer)"] += 1
            continue
        if args.seulement_url and not r.get("url_officielle"):
            stats["ignorés : pas d'URL (--seulement-url)"] += 1
            continue
        chemin = ressources / r["fichier_source"]
        if not chemin.exists():
            stats["introuvables sur le disque"] += 1
            continue
        try:
            rels = analyser_pdf(chemin, ar=(r.get("langue") == "ar"), propre=cle_inventaire(r))
        except Exception as e:
            stats[f"illisibles ({type(e).__name__})"] += 1
            continue
        stats["PDF analysés"] += 1
        propre = cle_inventaire(r)
        garde = 0
        for t in rels:
            if (t["fam"], t["cle"]) == propre:
                continue                                  # le texte se cite lui-même
            cibles = index.get((t["fam"], t["cle"]), [])
            if not cibles and t["type"] != "applique":
                manquants[(t["sens"], t["type"], t["brut"])] += 1
            sorties.append({
                "source_id": r["id"], "source_fichier": r["fichier_source"], "sens": t["sens"],
                "relation": t["type"],
                "articles_cibles": t["articles"], "cible_cite": t["brut"],
                "cible_id": "|".join(c["id"] for c in cibles),
                "cible_fichier": "|".join(c["fichier_source"] for c in cibles),
                "pages": ",".join(map(str, t["pages"])), "confiance": t["confiance"],
                "extrait": t["extrait"], "a_valider": ""})
            garde += 1
        if not garde:
            stats["PDF sans relation trouvée (laissés tels quels)"] += 1

    sorties.sort(key=lambda s: (s["source_id"], s["sens"], s["relation"], s["cible_cite"]))
    with open(args.sortie, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        w.writeheader()
        w.writerows(sorties)

    if args.maj_inventaire:
        maj_inventaire(args.inventaire, rows, sorties)

    print(f"{len(sorties)} relations proposées -> {args.sortie}")
    for k, v in stats.items():
        print(f"  {k} : {v}")
    print("  par type :", dict(Counter(s["relation"] for s in sorties).most_common()))
    print("  par confiance :", dict(Counter(s["confiance"] for s in sorties).most_common()))
    print("  cible présente dans le corpus :", sum(1 for s in sorties if s["cible_id"]),
          "| absente :", sum(1 for s in sorties if not s["cible_id"]))
    if manquants:
        sortie_m = Path(args.sortie).with_name("textes_manquants.csv")
        par_texte = {}
        for s_ in sorties:
            if not s_["cible_id"] and s_["relation"] != "applique":
                d = par_texte.setdefault(s_["cible_cite"], {"nb": 0, "relations": set(), "sources": set()})
                d["nb"] += 1
                d["relations"].add(f"{s_['relation']} ({s_['sens']})")
                d["sources"].add(s_["source_id"])
        with open(sortie_m, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["texte_cite", "nb_mentions", "relations", "documents_sources"])
            for k, d in sorted(par_texte.items(), key=lambda x: -x[1]["nb"]):
                w.writerow([k, d["nb"], " | ".join(sorted(d["relations"])), " ".join(sorted(d["sources"]))])
        print(f"Textes cités (abrogés/modifiés) mais ABSENTS du corpus : {len(par_texte)} -> {sortie_m.name}")
        for (sens, typ, brut), n in manquants.most_common(5):
            print(f"  - {brut} ({typ}, {sens}, {n}x)")


if __name__ == "__main__":
    main()
