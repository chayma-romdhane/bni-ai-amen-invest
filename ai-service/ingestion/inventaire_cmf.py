"""Inventaire des textes de référence du CMF (carte P0-8).

Lit UNE fois la page https://www.cmf.tn/?q=textes-de-référence et écrit un CSV :
rubrique, intitulé, URL française, URL arabe, type, doublon, remarque.
Aucun PDF n'est téléchargé.

Usage :
    python -m ingestion.inventaire_cmf                    # lit la page en ligne
    python -m ingestion.inventaire_cmf --html page.html   # analyse un fichier déjà enregistré
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib import robotparser
from urllib.parse import unquote, urljoin, urlparse

import requests
from bs4 import BeautifulSoup, Comment

# --------------------------------------------------------------------------
# Réglages
# --------------------------------------------------------------------------
BASE = "https://www.cmf.tn"
PAGE_URL = "https://www.cmf.tn/?q=textes-de-r%C3%A9f%C3%A9rence"
ROBOTS_URL = f"{BASE}/robots.txt"
# Identifie le robot auprès du site. Pas d'adresse personnelle ici.
USER_AGENT = "BNI-AI-inventaire/0.1 (projet interne Amen Invest)"

DELAI_PAR_DEFAUT = 10  # secondes, si le robots.txt ne dit rien

# Seuls ces dossiers contiennent des textes de référence ou des guides.
# Tout autre PDF trouvé dans la zone est signalé en fin de traitement, pas ajouté.
PREFIXES_PDF = (
    "/sites/default/files/pdfs/reglementation/",
    "/sites/default/files/pdfs/documentation/guides/",
)

ROOT = Path(__file__).resolve().parents[2]  # racine du dépôt
SORTIE_PAR_DEFAUT = ROOT / "docs" / "corpus" / "inventaire_cmf.csv"
DOSSIER_BRUT = ROOT / "data" / "brut"  # /data/ est ignoré par Git

COLONNES = ["id", "rubrique", "intitule", "url_fr", "url_ar", "type_document", "doublon_de", "remarque"]

# Début d'intitulé -> type de document (à relire à la main dans le CSV)
TYPES = [
    ("loi", "loi"),
    ("décret", "decret"),
    ("decret", "decret"),
    ("arrêté", "arrete"),
    ("arrete", "arrete"),
    ("règlement", "reglement"),
    ("reglement", "reglement"),
    ("décision", "decision"),
    ("decision", "decision"),
    ("circulaire", "circulaire"),
    ("code", "code"),
    ("statut", "statut"),
    ("guide", "guide"),
    ("modèle", "modele"),
    ("cahier des charges", "annexe"),
    ("tableaux", "annexe"),
]


# --------------------------------------------------------------------------
# Petites fonctions de nettoyage
# --------------------------------------------------------------------------
def nettoyer(texte: str) -> str:
    """Espaces propres, pas d'espace avant la ponctuation, pas de puces ni de points aux bords."""
    t = texte.replace("\xa0", " ")
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s+([,.;:)])", r"\1", t)
    t = re.sub(r"\(\s+", "(", t)
    return t.strip(" .-–*•")


def enlever_version_arabe(texte: str) -> str:
    t = re.sub(r"\(?\s*version\s+arab\w*\s*\)?", " ", texte, flags=re.IGNORECASE)
    t = re.sub(r"\(\s*\)", " ", t)
    return nettoyer(t)


def deviner_type(intitule: str) -> str:
    t = intitule.lower().lstrip("*[ ")
    for debut, type_doc in TYPES:
        if t.startswith(debut):
            return type_doc
    if "guide" in t:
        return "guide"
    return "autre"


def genre_du_lien(texte: str) -> str:
    """'ar' = lien « version arabe » ; 'chemin' = lien dont le texte est une URL ; 'fr' = le reste."""
    if re.search(r"arab", texte, re.IGNORECASE):
        return "ar"
    if texte.startswith(("/", "http")):
        return "chemin"
    return "fr"


def est_pdf_cible(url: str) -> bool:
    p = urlparse(url)
    return (
        p.netloc.endswith("cmf.tn")
        and p.path.lower().endswith(".pdf")
        and p.path.startswith(PREFIXES_PDF)
    )


def cle_url(url: str) -> str:
    return unquote(url).strip().lower()


# --------------------------------------------------------------------------
# Analyse du HTML 
# --------------------------------------------------------------------------
def texte_propre(bloc, exclus: set[int]) -> str:
    """Texte d'un <li> ou <p>, sans celui de ses blocs imbriqués ni des liens exclus."""
    if bloc.name not in ("li", "p"):
        return ""
    morceaux = []
    for s in bloc.find_all(string=True):
        if isinstance(s, Comment):
            continue
        if s.find_parent(["li", "p"]) is not bloc:
            continue
        lien = s.find_parent("a")
        if lien is not None and id(lien) in exclus:
            continue
        morceaux.append(str(s))
    return nettoyer("".join(morceaux))


def parse_inventaire(html) -> tuple[list[dict], list[dict]]:
    """Retourne (lignes, ignores). `html` peut être du texte ou des octets."""
    soup = BeautifulSoup(html, "html.parser")
    for br in soup.find_all("br"):
        br.replace_with(" ")

    # 1) Parcours dans l'ordre du document : rubriques (h3) et liens (a)
    rubrique = None
    en_zone = False
    liens: list[dict] = []
    ignores: list[dict] = []

    for el in soup.find_all(["h2", "h3", "a"]):
        if el.name == "h2":
            if en_zone:
                break  # fin de la zone des textes (menus et blocs latéraux après)
            continue
        if el.name == "h3":
            titre = nettoyer(el.get_text(""))
            if titre:
                rubrique, en_zone = titre, True
            continue
        if not en_zone:
            continue
        href = (el.get("href") or "").strip()
        if not href or href.startswith(("#", "mailto:", "javascript:")):
            continue
        url = urljoin(PAGE_URL, href)
        texte = nettoyer(el.get_text(""))
        if est_pdf_cible(url):
            bloc = el.find_parent(["li", "p"]) or el.parent
            liens.append(
                {"el": el, "bloc": bloc, "rubrique": rubrique, "url": url,
                 "texte": texte, "genre": genre_du_lien(texte)}
            )
        else:
            ignores.append({"rubrique": rubrique, "texte": texte, "url": url})

    # 2) Regroupement des liens par bloc (un <li> ou <p> = en général un texte)
    blocs: dict[int, dict] = {}
    for lien in liens:
        b = blocs.setdefault(id(lien["bloc"]), {"bloc": lien["bloc"], "liens": []})
        b["liens"].append(lien)

    # 3) Une ou plusieurs entrées par bloc
    lignes: list[dict] = []
    for groupe in blocs.values():
        entrees: list[dict] = []
        par_url: dict[str, dict] = {}
        exclus = {id(l["el"]) for l in groupe["liens"] if l["genre"] in ("ar", "chemin")}
        rub = groupe["liens"][0]["rubrique"]

        def nouvelle(url_fr="", url_ar="", parts=None, remarque=None, rub=rub, entrees=entrees):
            e = {"rubrique": rub, "url_fr": url_fr, "url_ar": url_ar,
                 "parts": parts or [], "remarques": [remarque] if remarque else []}
            entrees.append(e)
            return e

        for lien in groupe["liens"]:
            if lien["genre"] == "ar":
                cible = entrees[-1] if entrees else None
                if cible is not None and not cible["url_ar"]:
                    cible["url_ar"] = lien["url"]
                else:
                    nouvelle(url_ar=lien["url"], remarque="lien arabe sans lien français associé")
            elif lien["genre"] == "chemin":
                if entrees and cle_url(entrees[-1]["url_fr"]) != cle_url(lien["url"]):
                    entrees[-1]["remarques"].append(f"autre URL affichée en clair : {lien['url']}")
            else:
                cle = cle_url(lien["url"])
                if cle in par_url:
                    par_url[cle]["parts"].append(lien["texte"])  # intitulé coupé en deux liens
                else:
                    par_url[cle] = nouvelle(url_fr=lien["url"], parts=[lien["texte"]])

        entrees_fr = [e for e in entrees if e["url_fr"]]
        propre = enlever_version_arabe(texte_propre(groupe["bloc"], exclus))

        for e in entrees:
            if len(entrees_fr) == 1 and e["url_fr"]:
                e["intitule"] = propre
            elif e["url_fr"]:
                e["intitule"] = enlever_version_arabe(" ".join(e["parts"]))
                e["remarques"].append("bloc à plusieurs liens : intitulé limité au texte du lien")
            else:
                e["intitule"] = propre

        for e in entrees:
            intitule = e["intitule"]
            type_doc = deviner_type(intitule)
            m = re.search(r"\b(nouveau|ancien)\b", intitule, re.IGNORECASE)
            if m:
                e["remarques"].append(f"mention « {m.group(1).lower()} » sur la page")
            if type_doc in ("loi", "decret", "arrete", "decision") and len(intitule) < 60:
                e["remarques"].append("intitulé court, à vérifier")
            if not intitule:
                e["remarques"].append("intitulé vide")
            lignes.append(
                {"rubrique": e["rubrique"], "intitule": intitule, "url_fr": e["url_fr"],
                 "url_ar": e["url_ar"], "type_document": type_doc,
                 "doublon_de": "", "remarque": " | ".join(e["remarques"])}
            )

    # 4) Identifiants et doublons (même URL française dans plusieurs rubriques)
    premiere: dict[str, str] = {}
    for n, ligne in enumerate(lignes, start=1):
        ligne["id"] = f"T{n:03d}"
        if ligne["url_fr"]:
            cle = cle_url(ligne["url_fr"])
            if cle in premiere:
                ligne["doublon_de"] = premiere[cle]
            else:
                premiere[cle] = ligne["id"]
    return lignes, ignores


# --------------------------------------------------------------------------
# Réseau : robots.txt puis UNE requête sur la page
# --------------------------------------------------------------------------
def telecharger() -> bytes:
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT

    print("1/3 Lecture de robots.txt ...")
    r = session.get(ROBOTS_URL, timeout=30)
    r.raise_for_status()
    rp = robotparser.RobotFileParser()
    rp.parse(r.text.splitlines())
    if not rp.can_fetch(USER_AGENT, PAGE_URL):
        sys.exit("ARRET : la page est interdite aux robots par le robots.txt.")
    delai = rp.crawl_delay(USER_AGENT) or DELAI_PAR_DEFAUT
    print(f"    Page autorisée. Délai demandé entre deux requêtes : {delai} s")

    print(f"    Attente de {delai} s avant la requête suivante ...")
    time.sleep(delai)

    print("2/3 Téléchargement de la page (une seule requête) ...")
    r = session.get(PAGE_URL, timeout=60)
    r.raise_for_status()
    return r.content


def ecrire_csv(lignes: list[dict], chemin: Path) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", newline="", encoding="utf-8-sig") as f:  # BOM : accents corrects dans Excel
        w = csv.DictWriter(f, fieldnames=COLONNES, extrasaction="ignore")
        w.writeheader()
        w.writerows(lignes)


def afficher_resume(lignes: list[dict], ignores: list[dict], chemin: Path) -> None:
    uniques = [l for l in lignes if not l["doublon_de"]]
    paires = [l for l in uniques if l["url_fr"] and l["url_ar"]]
    sans_arabe = [l for l in uniques if l["url_fr"] and not l["url_ar"]]
    doublons = [l for l in lignes if l["doublon_de"]]
    remarques = [l for l in lignes if l["remarque"]]
    rubriques = {l["rubrique"] for l in lignes}

    print("\n=== Résumé ===")
    print(f"Rubriques                      : {len(rubriques)}")
    print(f"Lignes au total                : {len(lignes)}")
    print(f"Textes uniques (hors doublons) : {len(uniques)}")
    print(f"  dont paires FR + AR          : {len(paires)}")
    print(f"  dont français seul           : {len(sans_arabe)}")
    print(f"Doublons                       : {len(doublons)}")
    print(f"Lignes avec remarque           : {len(remarques)}")
    print(f"Liens ignorés dans la zone     : {len(ignores)}")
    for i in ignores[:15]:
        print(f"   - [{i['rubrique']}] {i['texte'][:50]} -> {i['url'][:90]}")
    if len(ignores) > 15:
        print(f"   ... et {len(ignores) - 15} autres")
    print(f"\nFichier écrit : {chemin}")


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    ap = argparse.ArgumentParser(description="Inventaire des textes de référence du CMF (P0-8).")
    ap.add_argument("--html", type=Path, help="Analyser un fichier HTML déjà enregistré (aucune requête réseau).")
    ap.add_argument("--sortie", type=Path, default=SORTIE_PAR_DEFAUT, help="Chemin du CSV produit.")
    args = ap.parse_args()

    if args.html:
        contenu = args.html.read_bytes()
        print(f"Lecture du fichier local : {args.html}")
    else:
        contenu = telecharger()
        DOSSIER_BRUT.mkdir(parents=True, exist_ok=True)
        jour = datetime.now().astimezone().date().isoformat()
        brut = DOSSIER_BRUT / f"cmf_textes_reference_{jour}.html"
        brut.write_bytes(contenu)
        print(f"    HTML brut enregistré : {brut}")

    print(f"    SHA-256 de la page : {hashlib.sha256(contenu).hexdigest()}")
    print("3/3 Analyse ...")
    lignes, ignores = parse_inventaire(contenu)
    if not lignes:
        sys.exit("ARRET : aucun texte trouvé. La structure de la page a peut-être changé.")
    ecrire_csv(lignes, args.sortie)
    afficher_resume(lignes, ignores, args.sortie)


if __name__ == "__main__":
    main()