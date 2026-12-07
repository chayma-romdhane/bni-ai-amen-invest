"""
BNI-AI — Relations entre textes (graphe) : modifie, abroge, remplace, applique, renvoie_a, exception_de,
cite, concerne, traduction_de

Ce que fait le script
  - lit inventaire.csv (ids, numéros, langues) puis ouvre directement les PDF locaux du dossier ressources,
    sans dépendre des URL ;
  - TRADUCTIONS : relie chaque texte arabe à son jumeau français d'après le nom du fichier (« … - version
    arabe.pdf ») ou, à défaut, le type + numéro. Aucun PDF n'est lu pour cela ;
  - FRANÇAIS : repère les phrases du dispositif (« Sont abrogées les dispositions de la loi n° … », « Les
    articles … sont modifiés comme suit », « par dérogation à … », « conformément à … », visas « Vu … »…) ;
  - ARABE : lit les textes arabes qui n'ont PAS de traduction française (les autres sont lus côté français).
    L'ordre des mots et des chiffres, souvent à l'envers dans les PDF arabes, est rétabli automatiquement ;
  - SCANS : avec --ocr, lit les PDF scannés par reconnaissance de caractères (Tesseract, français et arabe) ;
    le résultat est mémorisé dans ocr_cache/ pour ne jamais refaire une page ;
  - écrit relations_candidates.csv : une ligne par relation, avec la phrase d'origine, la page et l'origine
    (texte, ocr, nom_de_fichier). `a_valider = oui` pour les relations qui changent un statut (abroge, remplace,
    modifie, exception_de) : à relire et à marquer dans la colonne `valide`. Les autres (cite, renvoie_a,
    applique, concerne, traduction_de) sont acceptées automatiquement.

Ce que le script NE fait PAS
  - il n'écrit rien dans la base ; sans --maj-inventaire il ne touche à aucun fichier existant.
    Avec --maj-inventaire, il remplit dans inventaire.csv le statut_connu des textes CITÉS
    (abrogé / modifié) tant qu'il valait « inconnu », ajoute les colonnes `relations` et `statut_auto`
    (oui = déduit automatiquement, à valider) et ne remplace JAMAIS un statut saisi à la main ;
  - un texte indique ce QU'IL modifie, pas s'il a lui-même été modifié depuis : « aucune relation
    trouvée » ne veut donc PAS dire « en vigueur » (le statut reste « inconnu »).

Limites connues
  - Français : règles testées sur des phrases types de lois et de décrets tunisiens (tests/).
  - Arabe et OCR : confiance « faible » ou « moyenne » au mieux ; à relire systématiquement. Vérifiez la lecture
    d'un PDF avant de lancer le tout :  python extraire_relations.py --voir-texte D0061 [--ocr]
  - OCR : environ 2 à 5 secondes par page ; --ocr-pages limite le nombre de pages lues par PDF (80 par défaut).

Usage :
    pip install -r scripts/requirements.txt
    python scripts/extraire_relations.py --inventaire data/inventaire.csv --ressources "<dossier des PDF>"
    python scripts/extraire_relations.py --pilote --maj-inventaire        # corpus pilote + écrire dans l'inventaire
    python scripts/extraire_relations.py --ocr                            # + PDF scannés (Tesseract requis)
    python scripts/extraire_relations.py --voir-texte D0061               # contrôler la lecture d'un document
    options : --sans-arabe  --jumeaux-ar  --ocr-pages N  --ocr-cache DOSSIER  --seulement-url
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


MOTS_AR = ("لسنة", "عدد", "الفصل", "القانون", "الجمهورية", "المؤرخ", "الامر", "يلغى", "تنقح")


def score_ar(t):
    """Nombre de mots-outils juridiques arabes reconnus : mesure si le texte est dans le bon sens."""
    t = re.sub("[أإآ]", "ا", re.sub(r"[ً-ٟـ]", "", t))
    return sum(t.count(m) for m in MOTS_AR)


def _chiffres_a_l_endroit(t):
    return re.sub(r"\d+", lambda m: m.group(0)[::-1], t)


def _inverser_ligne(l):
    """Caractères d'une ligne stockés en ordre visuel : on renverse tout, puis les chiffres à l'endroit."""
    return _chiffres_a_l_endroit(l[::-1])


def _inverser_mots(l):
    """Mots stockés en ordre visuel (chaque mot est correct, mais la ligne se lit de gauche à droite)
    et nombres écrits à l'envers (« 3002 » pour 2003) : ordre des mots et des chiffres rétablis."""
    return _chiffres_a_l_endroit(" ".join(reversed(l.split(" "))))


def _inverser_blocs(l):
    """Blocs stockés en ordre visuel : chaque bloc de mots arabes est correct, chaque nombre est à l'envers
    (« 3002 »), et l'ordre des blocs sur la ligne est inversé. C'est ce que produit souvent l'extraction de PDF
    mêlant arabe et chiffres."""
    blocs = re.findall(r"[؀-ۿ]+(?:[ \t]+[؀-ۿ]+)*|[^؀-ۿ]+", l)
    return re.sub(r" {2,}", " ", " ".join(_chiffres_a_l_endroit(b).strip() for b in reversed(blocs)))


def _qualite_ar(t):
    """Citations de textes arabes reconnues (très fiable : l'année doit être plausible) + mots-outils reconnus."""
    n = unicodedata.normalize("NFKC", t).translate(CHIFFRES_AR)
    n = re.sub("[أإآ]", "ا", re.sub(r"[ً-ٟـ]", "", n))
    cites = sum(1 for rx in (RE_CITE_AR, RE_CITE_AR_INV) for m in rx.finditer(n) if 1950 <= int(m["annee"]) <= 2100)
    return 5 * cites + score_ar(t)


def redresser_ar(t):
    """Choisit le meilleur sens de lecture d'une page arabe parmi quatre : tel quel, caractères inversés,
    mots inversés, blocs inversés. On garde l'original sauf si une variante est nettement meilleure."""
    lignes = t.split("\n")
    variantes = [t] + ["\n".join(f(l) for l in lignes) for f in (_inverser_ligne, _inverser_mots, _inverser_blocs)]
    notes = [_qualite_ar(v) for v in variantes]
    meilleur = max(range(len(variantes)), key=lambda k: (notes[k], -k))
    return variantes[meilleur] if notes[meilleur] > 1.5 * notes[0] + 1 else t


def texte_natif(chemin):
    """[texte brut de chaque page]. PyMuPDF si installé (plus fiable pour l'arabe), sinon pypdf."""
    try:
        import pymupdf
        with pymupdf.open(lp(chemin)) as doc:
            return [pg.get_text() or "" for pg in doc]
    except ImportError:
        pass
    out = []
    for pg in PdfReader(lp(chemin)).pages:
        try:
            out.append(pg.extract_text() or "")
        except Exception:
            out.append("")
    return out


LANGUES_OCR = {"fr": "fra", "ar": "ara", "fr/ar": "ara+fra"}


def texte_ocr(chemin, langue, cle_cache, dossier_cache, max_pages=80, dpi=250):
    """OCR d'un PDF scanné (Tesseract) ; chaque page est mémorisée dans ocr_cache/ : on ne refait jamais
    deux fois la même page (l'OCR coûte plusieurs secondes par page)."""
    try:
        import pymupdf
        import pytesseract
        from PIL import Image
    except ImportError as e:
        raise SystemExit(f"OCR impossible : module manquant ({e.name}). Installez : pip install pymupdf pytesseract pillow "
                         "et Tesseract (https://github.com/UB-Mannheim/tesseract/wiki) avec les langues Français et Arabic.")
    lang = LANGUES_OCR.get(langue, "ara+fra")
    dossier = Path(dossier_cache) / cle_cache
    dossier.mkdir(parents=True, exist_ok=True)
    pages = []
    with pymupdf.open(lp(chemin)) as doc:
        for no, pg in enumerate(doc, 1):
            if no > max_pages:
                break
            f = dossier / f"{no:04d}.{lang.replace('+', '_')}.txt"
            if f.exists():
                pages.append(f.read_text(encoding="utf-8"))
                continue
            pix = pg.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
            img = Image.frombytes("L", (pix.width, pix.height), pix.samples)
            try:
                t = pytesseract.image_to_string(img, lang=lang)
            except pytesseract.TesseractError as e:
                raise SystemExit(f"Tesseract a échoué ({e}). La langue « {lang} » est-elle installée ? (tesseract --list-langs)")
            except pytesseract.TesseractNotFoundError:
                raise SystemExit("Tesseract n'est pas installé ou n'est pas dans le PATH "
                                 "(https://github.com/UB-Mannheim/tesseract/wiki).")
            f.write_text(t, encoding="utf-8")
            pages.append(t)
    return pages


def texte_du_pdf(chemin, ar=False, ocr=None):
    """Texte normalisé de tout le PDF (les phrases peuvent traverser les pages) + début de chaque page.
    ocr = dict(langue, cle, dossier, max_pages) pour lire un PDF scanné par reconnaissance de caractères."""
    brutes = texte_ocr(chemin, ocr["langue"], ocr["cle"], ocr["dossier"], ocr.get("max_pages", 80)) if ocr else texte_natif(chemin)
    texte, debuts = "", []
    for no, brut in enumerate(brutes, 1):
        if ar:
            brut = redresser_ar(unicodedata.normalize("NFKC", brut))
        t = normaliser(brut)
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


# OCR arabe : « القانون » et « لسنة » sont souvent déformés ; on s'appuie sur « عدد » + deux nombres
RE_CITE_AR_OCR = re.compile(r"(?P<avant>\S{0,12}\s+)?عدد\s+(?P<seq>\d{1,4})\s+\S{2,7}\s+(?P<annee>(?:19|20)\d{2})\b")


def cle_texte(annee, seq):
    """('94', '117') -> '1994-117' ; ('2006', '795') -> '2006-795'."""
    a = int(annee)
    if a < 100:
        a += 1900 if a >= 50 else 2000
    return f"{a}-{int(seq)}"


def citations(page, ar, flou=False):
    """[(début, fin, famille, clé, texte_cité)] triées par position. flou : OCR arabe, lecture tolérante."""
    out = []
    if ar:
        for rx in (RE_CITE_AR, RE_CITE_AR_INV):
            for m in rx.finditer(page):
                fam = "loi" if m["genre"].startswith("القانون") else "décret"
                out.append((m.start(), m.end(), fam, cle_texte(m["annee"], m["seq"]), m.group(0)))
        if flou and not out:
            for m in RE_CITE_AR_OCR.finditer(page):
                fam = "décret" if re.search("امر|مرسوم", m["avant"] or "") else "loi"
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
REMPL_AR = re.compile(r"و(?:يعوض|تعوض|يعوضه|تعوضه)|الغاء\s+و?تعويض")
EXC_AR = re.compile(r"باستثناء|استثناء\s+من|خلافا\s+لاحكام|خلافا\s+للتشريع")
RENVOI_AR = re.compile(r"طبقا\s+لاحكام|وفقا\s+لاحكام|على\s+معنى|حسب\s+احكام|المنصوص\s+عليه|المشار\s+اليه|كما\s+حددها")

# --- nouveaux types : exception, renvoi, remplacement d'un texte entier
EXC_FR = re.compile(r"\bpar\s+d[ée]rogation\b|\bd[ée]rog(?:e|ent|eant|eance)\w*|\bnonobstant\b|\b[àa]\s+l'exception\b|\bsauf\s+dispositions\b", re.I)
RENVOI_FR = re.compile(
    r"\bconform[ée]ment\s+(?:[àa]|aux?)\b|\bdans\s+les\s+(?:conditions|limites|cas|formes)\s+(?:pr[ée]vu|fix[ée]|d[ée]fini|vis[ée])\w*"
    r"|\b(?:pr[ée]vu|vis[ée]|d[ée]fini|fix[ée]|[ée]num[ée]r[ée]|mentionn[ée]|prescrit|d[ée]termin[ée])\w*\s+(?:[àa]|aux?|par|dans)\b"
    r"|\bau\s+sens\s+(?:de|des|du)\b|\bselon\s+les\s+dispositions\b|\bsous\s+r[ée]serve\s+(?:des\s+dispositions|de)\b"
    r"|\ben\s+vertu\s+(?:de|des|du)\b|\btel(?:le)?s?\s+que\s+(?:d[ée]fini|fix[ée]|pr[ée]vu)\w*|\baux\s+dispositions\s+(?:de|du|des)\b", re.I)
REMPL_FR = re.compile(r"\bremplac\w*", re.I)
AUTRE_MODIF_FR = re.compile(r"\b(?:modifi|ajout|insér|compl[ée]t)\w*", re.I)
# « … remplace le décret n° … » : remplacement d'un texte ENTIER (la citation suit immédiatement)
REMPL_TEXTE = re.compile(r"\bremplac\w*\s+(?:le|la|les|l')\s*$", re.I)
TITRE_SUIVANT = re.compile(r"^[^.;:]{0,60}?\b(?:modifiant|abrogeant|compl[ée]tant|portant\s+(?:modification|abrogation|compl[ée]ment))\b", re.I)
ZONE_TITRE = 900      # une citation dans les 900 premiers caractères décrit l'objet du texte (titre, préambule)

TYPES = ["modifie", "abroge", "remplace", "applique", "renvoie_a", "exception_de", "cite", "concerne", "traduction_de"]
# ordre de force : un texte qui abroge une loi la cite aussi, mais on ne garde pas l'arête « cite » en double
FORCE = {t: n for n, t in enumerate(["abroge", "remplace", "modifie", "exception_de", "applique", "renvoie_a",
                                      "concerne", "cite", "traduction_de"])}
FAIBLES = {"renvoie_a", "concerne", "cite"}
# relations qui changent (ou peuvent changer) le statut d'un texte : elles seules demandent une validation humaine
A_VALIDER = {"abroge", "remplace", "modifie", "exception_de"}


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


def _extrait(page, a, b):
    return " ".join(page[max(0, a):b].split())[:350]


def interpreter(page, debut, fin, ar, propre=None):
    """Relation exprimée autour d'une citation. Renvoie toujours un dict (au pire `cite`).
    type    : l'un de TYPES ;  portee : « partielle » pour une abrogation d'articles seulement ;
    sens    : « sortante » = le texte lu agit sur le texte cité ;
              « entrante » = le texte cité agit sur le texte lu (annotation d'une version consolidée)."""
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
    dans_titre = debut < ZONE_TITRE

    def res(typ, conf, articles="", sens="sortante", portee="", ext=None):
        return dict(type=typ, articles=articles, confiance=conf, sens=sens, portee=portee,
                    extrait=ext or _extrait(page, debut_phrase, fin + len(phrase_ap)))

    if (VISA_AR if ar else VISA_FR).search(phrase_av):
        return res("cite", "moyenne" if ar else "haute", ext=_extrait(page, debut - 120, fin + 60))      # visa : « Vu la loi n° … »

    if not ar:
        # -- annotation de version consolidée : le texte cité a modifié / abrogé CE texte
        m_an = ANNOT.search(phrase_av)
        if m_an:
            ab_ = m_an["v"].lower().startswith("abrog")
            return res("abroge" if ab_ else "modifie", "haute", sens="entrante", portee="partielle" if ab_ else "",
                       ext=_extrait(page, debut - 120, fin + 60))
        # -- en-tête « Telle que modifiée par … » en début de document
        m_en = ENTETE.search(phrase_long)
        if m_en:
            prefixe = phrase_long[:m_en.start()]
            titre_propre = bool(propre) and len(prefixe) < 250 and any(
                cle_texte(c["annee"], c["seq"]) == propre[1] for c in RE_CITE_FR.finditer(prefixe))
            if debut < 4000 and (len(prefixe.strip()) <= 12 or titre_propre):
                return res("modifie", "moyenne", sens="entrante", ext=_extrait(page, debut - 120, fin + 60))
            return res("cite", "moyenne", ext=_extrait(page, debut - 120, fin + 60))
        # -- titre d'un AUTRE texte collé dans le même PDF (« Loi n° 2012-25 …, modifiant … de la loi n° 2012-1 »)
        mt = None
        for mt in TITRE_AUTRE.finditer(phrase_av):
            pass
        if mt and propre and cle_texte(mt.group(1), mt.group(2)) != propre[1]:
            return None
        # -- le texte cité décrit un autre texte (« modifié par », « ratifié par », « portant application de la »)
        if PORTANT_APPL.search(phrase_av):
            return res("applique", "moyenne") if dans_titre else res("cite", "moyenne")
        if PAR.search(phrase_av):
            return res("cite", "moyenne")

    if ar:
        ab, mo = bool(ABROG_AR.search(phrase_av)), bool(MODIF_AR.search(phrase_av))
        co, ap = bool(COMPL_AR.search(phrase_av)), bool(APPL_AR.search(phrase_av))
        rp, mo_autre = bool(REMPL_AR.search(phrase_av)), False
        ex, rv = bool(EXC_AR.search(phrase_av[-160:])), bool(RENVOI_AR.search(phrase_av[-160:]))
        m_art, apres_seul, liste, rp_texte = ART_AR.search(phrase_av), False, False, False
    else:
        ab, mo, co, ap, apres_seul = _drapeaux_fr(phrase_av, phrase_ap)
        liste = False
        if not (ab or mo or co or ap or apres_seul):
            intro = _intro_liste(page, debut_phrase)
            if intro and not VISA_FR.search(intro):
                ab, mo, co, ap, _ = _drapeaux_fr(intro)
                liste = True
        m_art = ART_FR.search(phrase_av) or PART_FR.search(phrase_av)
        m_ap = APRES_FR.search(phrase_ap[:150])
        rp = bool(REMPL_FR.search(phrase_av)) or bool(REMPL_APRES_FR.search(phrase_ap)) or (bool(m_ap) and m_ap.group(1).lower().startswith("remplac"))
        mo_autre = bool(AUTRE_MODIF_FR.search(phrase_av)) or (bool(m_ap) and m_ap.group(1).lower().startswith(("modifi", "compl")))
        ex, rv = bool(EXC_FR.search(phrase_av[-160:])), bool(RENVOI_FR.search(phrase_av[-200:]))
        rp_texte = bool(REMPL_TEXTE.search(phrase_av))

    articles = " ".join(m_art["art"].split()) if m_art else ""
    portee = ""
    if ab and not (mo and articles):
        if rp and not articles:
            typ = "remplace"                                 # « abroge et remplace le décret n° … »
        else:
            typ, portee = "abroge", ("partielle" if articles else "totale")
    elif mo or co:
        # « remplace le décret n° … » (texte entier, sans article) ; tout le reste = modification
        typ = "remplace" if (rp and not mo_autre and not articles and (rp_texte or apres_seul)) else "modifie"
    elif ex:
        typ = "exception_de"
    elif ap:
        typ = "applique"
    elif rv:
        typ = "renvoie_a"
    elif debut < 120 and not phrase_av.strip():
        return None                                          # intitulé du texte lui-même, tout en haut de la page
    elif not ar and TITRE_SUIVANT.match(apres):
        return None                                          # intitulé d'un AUTRE texte : « Loi n° X, modifiant … »
    elif dans_titre:
        typ = "concerne"
    else:
        typ = "cite"

    if ar:
        confiance = "moyenne" if typ == "cite" else "faible"
    elif typ == "remplace" and not ab:
        confiance = "moyenne"
    elif typ in ("applique", "renvoie_a", "concerne") or apres_seul or liste:
        confiance = "moyenne"
    elif typ == "cite":
        confiance = "haute"
    else:
        confiance = "haute"
    return res(typ, confiance, articles, portee=portee)


RANG = {"faible": 0, "moyenne": 1, "haute": 2}


def analyser_pdf(chemin, ar, propre=None, ocr=None):
    """[{type, fam, cle, brut, articles, confiance, extrait, pages, portee, origine}] pour un PDF.
    ocr : si le PDF est scanné (voir texte_du_pdf) ; la confiance est alors plafonnée."""
    trouvees = {}
    texte, debuts = texte_du_pdf(chemin, ar, ocr)
    starts = [d for d, _ in debuts]
    plafond = "faible" if (ocr and ar) else "moyenne" if ocr else "haute"
    for debut, fin, fam, cle, brut in citations(texte, ar, flou=bool(ocr)):
        r = interpreter(texte, debut, fin, ar, propre)
        if not r:
            continue
        if RANG[r["confiance"]] > RANG[plafond]:
            r["confiance"] = plafond
        no = debuts[bisect_right(starts, debut) - 1][1]
        k = (r["sens"], r["type"], fam, cle)
        if k not in trouvees:
            trouvees[k] = dict(r, fam=fam, cle=cle, brut=" ".join(brut.split()), pages=[no],
                               origine="ocr" if ocr else "texte")
            continue
        t = trouvees[k]
        if no not in t["pages"]:
            t["pages"].append(no)
        if RANG[r["confiance"]] > RANG[t["confiance"]]:
            t.update(confiance=r["confiance"], extrait=r["extrait"])
        if r["articles"] and r["articles"] not in t["articles"]:
            t["articles"] = (t["articles"] + " ; " + r["articles"]).strip(" ;")
        if r["portee"] == "totale" or (r["portee"] and not t["portee"]):
            t["portee"] = r["portee"]
    return elaguer(list(trouvees.values()))


def elaguer(rels):
    """Un texte qui abroge une loi la cite aussi : on ne garde pas `cite`, `concerne` ou `renvoie_a` en plus
    d'une relation plus forte vers le même texte, et un seul des trois quand il n'y a rien de plus fort."""
    par_cible = {}
    for t in rels:
        par_cible.setdefault((t["sens"], t["fam"], t["cle"]), []).append(t)
    out = []
    for groupe in par_cible.values():
        fortes = [t for t in groupe if t["type"] not in FAIBLES]
        faibles = sorted((t for t in groupe if t["type"] in FAIBLES), key=lambda t: FORCE[t["type"]])
        out += fortes + ([] if fortes else faibles[:1])
    return out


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


COLONNES = ["source_id", "source_fichier", "sens", "relation", "portee", "articles_cibles", "cible_cite", "cible_id",
            "cible_fichier", "pages", "confiance", "origine", "extrait", "a_valider", "valide"]


# ---------------------------------------------------------------- traductions (arabe <-> français)
MARQUE_AR = re.compile(r"(?:[-–_(\s]+(?:version\s+arabe|arabe|ar))\)?$", re.I)


def _sans_accents(x):
    return unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()


def cle_nom(chemin):
    """(dossier, nom sans « n° », sans marque « version arabe », sans ponctuation), marque_arabe_présente."""
    p = str(chemin).replace("\\", "/")
    dossier, _, nom = p.rpartition("/")
    nom = re.sub(r"\.pdf$", "", nom, flags=re.I)
    marque = bool(MARQUE_AR.search(nom))
    nom = MARQUE_AR.sub("", nom)
    nom = re.sub(r"\bn\s*[°º]\s*", " ", nom, flags=re.I)
    nom = re.sub(r"[^a-z0-9]+", " ", _sans_accents(nom)).strip()
    return (dossier.lower(), nom), marque


def apparier_traductions(rows):
    """[(ligne arabe, ligne française, confiance, raison)] — sans lire un seul PDF.
    1. même dossier + même nom de fichier une fois retirée la marque « version arabe » (confiance haute) ;
    2. sinon même type + même numéro, s'il n'y a qu'une seule candidate (confiance moyenne)."""
    fr = [r for r in rows if r.get("langue") != "ar" and not r.get("doublon_de")]
    par_nom, par_num = {}, {}
    for r in fr:
        par_nom.setdefault(cle_nom(r["fichier_source"])[0], []).append(r)
        if (r.get("numero") or "").strip():
            par_num.setdefault(((r.get("type") or "").lower(), r["numero"].strip()), []).append(r)
    out = []
    for r in rows:
        if r.get("langue") != "ar" or r.get("doublon_de"):
            continue
        k, marque = cle_nom(r["fichier_source"])
        c = par_nom.get(k, [])
        if len(c) == 1:
            out.append((r, c[0], "haute" if marque else "moyenne",
                        "même nom de fichier" + (" (« version arabe » retiré)" if marque else "")))
            continue
        c = par_num.get(((r.get("type") or "").lower(), (r.get("numero") or "").strip()), []) if (r.get("numero") or "").strip() else []
        if len(c) == 1:
            out.append((r, c[0], "moyenne", "même type et même numéro"))
    return out


def statut_depuis(rel):
    """Statut du texte CIBLE d'après une relation (abroge | modifie | None)."""
    typ, portee, conf = rel["relation"], rel.get("portee", ""), rel["confiance"]
    if typ == "abroge":
        return "modifie" if portee == "partielle" else "abroge"
    if typ == "remplace":
        return "abroge" if conf == "haute" else "modifie"
    if typ == "modifie":
        return "modifie"
    return None


NOMS_FR = {"abroge": "abrogé par", "remplace": "remplacé par", "modifie": "modifié par", "applique": "appliqué par",
           "renvoie_a": "visé par", "exception_de": "objet d'une exception par", "cite": "cité par",
           "concerne": "objet de", "traduction_de": "traduit par"}
RESUME = A_VALIDER | {"applique", "traduction_de"}       # relations résumées dans la colonne `relations`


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
        resume = typ in RESUME
        if rel["sens"] == "sortante":                     # le texte lu agit sur les textes cités
            for cid in ids:
                if resume:
                    sortantes.setdefault(lu, []).append(f"{typ} {cid}{art}")
                    entrantes.setdefault(cid, []).append(f"{NOMS_FR[typ]} {lu}{art}")
                if sur:
                    noter(cid, statut_depuis(rel))
        else:                                             # le texte cité agit sur le texte lu (version consolidée)
            qui = "|".join(ids) or rel["cible_cite"]
            if resume:
                entrantes.setdefault(lu, []).append(f"{NOMS_FR[typ]} {qui}")
                for cid in ids:
                    sortantes.setdefault(cid, []).append(f"{typ} {lu}")
            if sur:
                noter(lu, statut_depuis(rel))
    # un texte, sa traduction et ses doublons exacts partagent le même statut (groupes de textes liés)
    parent = {r["id"]: r["id"] for r in rows}

    def racine(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def lier(a, b):
        if a in parent and b in parent:
            parent[racine(a)] = racine(b)

    par_fichier = {r["fichier_source"]: r["id"] for r in rows}
    for r in rows:
        if r.get("doublon_de") in par_fichier:
            lier(r["id"], par_fichier[r["doublon_de"]])
    for rel in relations:
        if rel["relation"] == "traduction_de":
            for cid in rel["cible_id"].split("|"):
                lier(rel["source_id"], cid)
    groupes = {}
    for r in rows:
        k = cle_inventaire(r)
        groupes.setdefault(("num",) + k if k else ("id", r["id"]), []).append(r["id"])
    for ids in groupes.values():
        for a in ids[1:]:
            lier(ids[0], a)
    membres = {}
    for r in rows:
        membres.setdefault(racine(r["id"]), []).append(r["id"])
    for ids in membres.values():
        st = next((deduit[i] for i in ids if deduit.get(i) == "abroge"), None) or next((deduit[i] for i in ids if i in deduit), None)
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
    for c in ("statut_connu", "relations", "statut_auto"):
        if c not in champs:
            champs.append(c)
    chemin = Path(chemin)
    copie = chemin.with_name(chemin.stem + ".avant_relations.csv")
    if not copie.exists():                                # on ne remplace jamais la copie d'origine
        copie.write_bytes(chemin.read_bytes())
    tmp = chemin.with_name(chemin.name + ".tmp")           # écriture complète d'abord, puis remplacement :
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:      # un plantage ne laisse jamais un inventaire tronqué
        w = csv.DictWriter(f, fieldnames=champs, delimiter=";")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, chemin)
    n = sum(1 for r in rows if r["statut_auto"] == "oui")
    print(f"inventaire mis à jour : {chemin.name} ({n} statuts déduits, {conflits} conflits avec un statut "
          f"manuel) — copie d'origine : {copie.name}")


def verifier_ecriture(*chemins):
    """Évite de perdre plusieurs minutes d'analyse : un CSV ouvert dans Excel est verrouillé par Windows."""
    for c in chemins:
        c = Path(c)
        try:
            with open(c, "a"):
                pass
        except PermissionError:
            raise SystemExit(f"\n⛔ Impossible d'écrire dans « {c.name} » : le fichier est probablement ouvert dans "
                             "Excel (ou verrouillé par OneDrive).\n   Fermez-le puis relancez la commande.")


def main():
    ap = argparse.ArgumentParser(description="Relations candidates entre textes (à valider).")
    ap.add_argument("--inventaire", default=str(ICI / "inventaire.csv"))
    ap.add_argument("--ressources", default=str(ICI.parent / "ressources"))
    ap.add_argument("--sortie", default=str(ICI / "relations_candidates.csv"))
    ap.add_argument("--pilote", action="store_true", help="seulement les fichiers pilote = oui")
    ap.add_argument("--seulement-url", action="store_true",
                    help="ne lire que les fichiers qui ont une URL officielle (par défaut : tous les PDF "
                         "présents dans le dossier ressources)")
    ap.add_argument("--sans-arabe", action="store_true", help="ne pas lire les textes arabes")
    ap.add_argument("--jumeaux-ar", action="store_true",
                    help="lire aussi les textes arabes qui ont une traduction française dans le corpus "
                         "(par défaut on ne lit que le français : la relation est la même)")
    ap.add_argument("--ocr", action="store_true",
                    help="lire les PDF scannés par OCR (Tesseract ; lent, résultat mémorisé dans --ocr-cache)")
    ap.add_argument("--ocr-cache", default=str(ICI / "ocr_cache"))
    ap.add_argument("--ocr-pages", type=int, default=80, help="nombre maximal de pages OCR par PDF (défaut 80)")
    ap.add_argument("--voir-texte", metavar="ID",
                    help="affiche le texte lu pour un document (ex. D0061) et s'arrête : sert à vérifier la lecture "
                         "d'un PDF arabe ou d'un scan avant de lancer toute l'extraction")
    ap.add_argument("--arabe", action="store_true", help=argparse.SUPPRESS)    # ancien nom, sans effet (arabe lu par défaut)
    ap.add_argument("--tous", action="store_true", help=argparse.SUPPRESS)     # ancien nom, sans effet
    ap.add_argument("--maj-inventaire", action="store_true",
                    help="écrire le résultat dans l'inventaire lui-même (statut_connu + colonnes relations / "
                         "statut_auto) ; une copie .avant_relations.csv est faite avant")
    args = ap.parse_args()

    if args.voir_texte:
        rows_ = charger_inventaire(args.inventaire)
        r = next((x for x in rows_ if x["id"] == args.voir_texte), None)
        if not r:
            raise SystemExit(f"{args.voir_texte} n'existe pas dans l'inventaire")
        langue = (r.get("langue") or "").strip()
        ocr = dict(langue=langue, cle=r["id"], dossier=args.ocr_cache, max_pages=args.ocr_pages) if (r.get("scanne") == "oui" and args.ocr) else None
        if r.get("scanne") == "oui" and not ocr:
            raise SystemExit("Ce PDF est scanné : ajoutez --ocr pour le lire.")
        texte, debuts = texte_du_pdf(Path(args.ressources) / r["fichier_source"], langue == "ar", ocr)
        print(f"{r['fichier_source']} — {len(debuts)} page(s) lue(s), {len(texte)} caractères"
              + (f", mots-outils arabes reconnus : {score_ar(texte)}" if langue == "ar" else ""))
        print("-" * 70, "\n" + texte[:1500])
        print("-" * 70, f"\ncitations de textes reconnues : {[c[4] for c in citations(texte, langue == 'ar', flou=bool(ocr))][:8]}")
        return

    sortie_m = Path(args.sortie).with_name("textes_manquants.csv")
    verifier_ecriture(args.sortie, sortie_m, *([args.inventaire] if args.maj_inventaire else []))

    ressources = Path(args.ressources)
    rows = charger_inventaire(args.inventaire)
    index = {}
    for r in rows:
        k = cle_inventaire(r)
        if k:
            index.setdefault(k, []).append(r)
    traductions = apparier_traductions(rows)
    avec_jumeau = {ar["id"] for ar, _, _, _ in traductions}

    stats = Counter()
    sorties, manquants = [], Counter()
    for ar_, fr_, conf, raison in traductions:           # traductions : aucune lecture de PDF nécessaire
        if args.pilote and ar_.get("pilote") != "oui" and fr_.get("pilote") != "oui":
            continue
        sorties.append({"source_id": ar_["id"], "source_fichier": ar_["fichier_source"], "sens": "sortante",
                        "relation": "traduction_de", "portee": "", "articles_cibles": "", "cible_cite": fr_["titre"] or fr_["fichier_source"],
                        "cible_id": fr_["id"], "cible_fichier": fr_["fichier_source"], "pages": "", "confiance": conf,
                        "origine": "nom_de_fichier", "extrait": raison, "a_valider": "non", "valide": ""})
    stats["traductions arabe → français trouvées sans lire les PDF"] = len(sorties)

    for r in rows:
        if args.pilote and r.get("pilote") != "oui":
            continue
        if r.get("doublon_de"):
            stats["ignorés : doublon exact"] += 1
            continue
        langue, ar = (r.get("langue") or "").strip(), r.get("langue") == "ar"
        if ar and args.sans_arabe:
            stats["ignorés : texte arabe (--sans-arabe)"] += 1
            continue
        if ar and r["id"] in avec_jumeau and not args.jumeaux_ar:
            stats["ignorés : arabe avec traduction française (lue côté français)"] += 1
            continue
        ocr = None
        if r.get("scanne") == "oui":
            if not args.ocr:
                stats["ignorés : PDF scanné (ajouter --ocr)"] += 1
                continue
            ocr = dict(langue=langue, cle=r["id"], dossier=args.ocr_cache, max_pages=args.ocr_pages)
        if args.seulement_url and not r.get("url_officielle"):
            stats["ignorés : pas d'URL (--seulement-url)"] += 1
            continue
        chemin = ressources / r["fichier_source"]
        if not chemin.exists():
            stats["introuvables sur le disque"] += 1
            continue
        try:
            rels = analyser_pdf(chemin, ar=ar, propre=cle_inventaire(r), ocr=ocr)
        except SystemExit:
            raise
        except Exception as e:
            stats[f"illisibles ({type(e).__name__})"] += 1
            continue
        stats["PDF analysés (OCR)" if ocr else "PDF analysés"] += 1
        propre = cle_inventaire(r)
        garde = 0
        for t in rels:
            if (t["fam"], t["cle"]) == propre:
                continue                                  # le texte se cite lui-même
            cibles = [c for c in index.get((t["fam"], t["cle"]), []) if c["id"] != r["id"]]
            if not cibles and t["type"] in ("abroge", "remplace", "modifie"):
                manquants[(t["sens"], t["type"], t["brut"])] += 1
            sorties.append({
                "source_id": r["id"], "source_fichier": r["fichier_source"], "sens": t["sens"],
                "relation": t["type"], "portee": t["portee"],
                "articles_cibles": t["articles"], "cible_cite": t["brut"],
                "cible_id": "|".join(c["id"] for c in cibles),
                "cible_fichier": "|".join(c["fichier_source"] for c in cibles),
                "pages": ",".join(map(str, t["pages"])), "confiance": t["confiance"], "origine": t["origine"],
                "extrait": t["extrait"], "a_valider": "oui" if t["type"] in A_VALIDER else "non", "valide": ""})
            garde += 1
        if not garde:
            stats["PDF sans relation trouvée (laissés tels quels)"] += 1

    sorties.sort(key=lambda s: (s["source_id"], s["sens"], FORCE[s["relation"]], s["cible_cite"]))
    with open(args.sortie, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        w.writeheader()
        w.writerows(sorties)

    if args.maj_inventaire:
        maj_inventaire(args.inventaire, rows, sorties)

    print(f"{len(sorties)} relations proposées -> {args.sortie}")
    for k, v in stats.items():
        print(f"  {k} : {v}")
    print("  par type :", {t: n for t, n in Counter(s["relation"] for s in sorties).most_common()})
    print("  par confiance :", dict(Counter(s["confiance"] for s in sorties).most_common()))
    a_val = sum(1 for s in sorties if s["a_valider"] == "oui")
    print(f"  à valider par vous (abroge / remplace / modifie / exception_de) : {a_val}"
          f" — les {len(sorties) - a_val} autres sont acceptées automatiquement")
    print("  cible présente dans le corpus :", sum(1 for s in sorties if s["cible_id"]),
          "| absente :", sum(1 for s in sorties if not s["cible_id"]))
    if manquants:
        par_texte = {}
        for s_ in sorties:
            if not s_["cible_id"] and s_["relation"] in ("abroge", "remplace", "modifie"):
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
