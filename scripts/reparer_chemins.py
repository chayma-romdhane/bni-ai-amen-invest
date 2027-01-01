#!/usr/bin/env python3
"""Retrouve les PDF « introuvables » grâce à leur EMPREINTE (sha256) et corrige l'inventaire.

Pourquoi : le nom ou le dossier d'un fichier change facilement (dossier renommé, nom tronqué par Windows,
espace en plus…), mais son contenu non. L'inventaire contient les 16 premiers caractères du sha256 de
chaque PDF : on les compare à ceux des fichiers réellement présents dans le dossier ressources.

  1. fichier_source : pour chaque ligne dont le fichier est introuvable, propose le fichier qui a la même
     empreinte (si plusieurs, celui dont le nom ressemble le plus ; sinon la ligne reste à traiter à la main) ;
  2. doublon_de : si le texte indiqué ne correspond à aucune ligne, le remplace par la ligne qui a la même empreinte.

Sans --appliquer, le script ne modifie RIEN : il affiche le rapport et écrit data/corrections_chemins.csv.
Avec --appliquer, il écrit l'inventaire (copie d'abord dans inventaire.avant_chemins.csv) ; seules les
colonnes fichier_source et doublon_de peuvent changer, les ids ne bougent jamais.

Usage :
    python scripts/reparer_chemins.py --ressources ressources              # rapport seulement
    python scripts/reparer_chemins.py --ressources ressources --appliquer  # corrige data/inventaire.csv
"""
import argparse
import csv
import difflib
import hashlib
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]


def lp(p):
    p = str(Path(p).resolve())
    return "\\\\?\\" + p if os.name == "nt" and not p.startswith("\\\\?\\") else p


def lire(chemin):
    brut = Path(chemin).read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        sys.exit("⛔ L'inventaire n'est pas en UTF-8 (enregistré depuis Excel ?). Rouvrez-le dans VS Code.")
    lignes = texte.splitlines()
    # l'inventaire est écrit tantôt avec « ; » (Excel français), tantôt avec « , » : on lit l'en-tête
    entete = lignes[0] if lignes else ""
    return list(csv.DictReader(lignes, delimiter=";" if entete.count(";") > entete.count(",") else ","))


def sha16(chemin):
    h = hashlib.sha256()
    with open(lp(chemin), "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()[:16]


def indexer(ressources):
    """{empreinte: [chemin relatif avec /, …]} pour tous les fichiers du dossier."""
    idx, n = {}, 0
    racine = Path(ressources)
    for dossier, _, fichiers in os.walk(lp(racine)):
        for nom in fichiers:
            chemin = Path(dossier) / nom
            rel = str(Path(os.path.relpath(str(chemin).replace("\\\\?\\", ""), str(racine.resolve()))).as_posix())
            try:
                idx.setdefault(sha16(chemin), []).append(rel)
                n += 1
            except OSError as e:
                print(f"  ⚠ illisible : {rel} ({e.__class__.__name__})")
    return idx, n


def ressemblance(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inventaire", default=str(RACINE / "data" / "inventaire.csv"))
    ap.add_argument("--ressources", required=True)
    ap.add_argument("--appliquer", action="store_true")
    a = ap.parse_args()

    rows = lire(a.inventaire)
    ress = Path(a.ressources)
    print(f"Lecture des empreintes des fichiers de {ress} …")
    idx, n = indexer(ress)
    print(f"  {n} fichiers lus\n")

    propositions, a_la_main = [], []
    for r in rows:
        if r.get("doublon_de"):
            continue                                        # un doublon n'est pas chargé : son fichier n'est pas requis
        if os.path.exists(lp(ress / r["fichier_source"])):   # lp : chemins de plus de 260 caractères sous Windows
            continue
        h = (r.get("sha256") or "").strip().lower()[:16]
        cand = idx.get(h, []) if h else []
        if not cand:
            noms = {Path(p).name: p for ps in idx.values() for p in ps}
            proches = difflib.get_close_matches(Path(r["fichier_source"]).name, list(noms), n=2, cutoff=0.5)
            a_la_main.append((r["id"], r["fichier_source"], "aucun fichier n'a cette empreinte"
                              + (f" ; noms proches : {', '.join(noms[p] for p in proches)}" if proches else "")))
            continue
        cand.sort(key=lambda p: -ressemblance(Path(p).name, Path(r["fichier_source"]).name))
        if len(cand) > 1 and ressemblance(Path(cand[0]).name, Path(r["fichier_source"]).name) == ressemblance(Path(cand[1]).name, Path(r["fichier_source"]).name):
            a_la_main.append((r["id"], r["fichier_source"], f"{len(cand)} fichiers identiques : {', '.join(cand)}"))
            continue
        propositions.append((r["id"], r["fichier_source"], cand[0],
                             "même empreinte" + (f" ({len(cand)} copies, nom le plus proche retenu)" if len(cand) > 1 else "")))

    # doublon_de : doit désigner le fichier_source d'une ligne de l'inventaire (après correction des chemins)
    nouveau = {r["id"]: r["fichier_source"] for r in rows}
    for i, _, nv, _ in propositions:
        nouveau[i] = nv
    existants = set(nouveau.values())
    par_sha = {}
    for r in rows:
        if not r.get("doublon_de") and (r.get("sha256") or "").strip():
            par_sha.setdefault(r["sha256"].strip().lower()[:16], []).append(r["id"])
    doublons = []
    for r in rows:
        d = r.get("doublon_de")
        if d and d not in existants:
            orig = [i for i in par_sha.get((r.get("sha256") or "").strip().lower()[:16], []) if i != r["id"]]
            if len(orig) == 1:
                doublons.append((r["id"], d, nouveau[orig[0]], f"même empreinte que {orig[0]}"))
            else:
                a_la_main.append((r["id"], d, "doublon_de ne correspond à aucune ligne et l'original n'est pas identifiable par empreinte"))

    print(f"Chemins à corriger : {len(propositions)}")
    for i, ancien, nv, raison in propositions:
        print(f"  {i}  {ancien}\n        -> {nv}   ({raison})")
    print(f"doublon_de à corriger : {len(doublons)}")
    for i, ancien, nv, raison in doublons:
        print(f"  {i}  « {ancien} »\n        -> « {nv} »   ({raison})")
    print(f"À traiter à la main : {len(a_la_main)}")
    for i, ancien, raison in a_la_main:
        print(f"  {i}  {ancien}\n        {raison}")

    sortie = Path(a.inventaire).with_name("corrections_chemins.csv")
    with open(sortie, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "colonne", "ancienne_valeur", "nouvelle_valeur", "raison"])
        for i, ancien, nv, raison in propositions:
            w.writerow([i, "fichier_source", ancien, nv, raison])
        for i, ancien, nv, raison in doublons:
            w.writerow([i, "doublon_de", ancien, nv, raison])
        for i, ancien, raison in a_la_main:
            w.writerow([i, "A_TRAITER_A_LA_MAIN", ancien, "", raison])
    print(f"\nRapport écrit : {sortie}")

    if not a.appliquer:
        print("Rien n'a été modifié. Ajoutez --appliquer pour corriger l'inventaire.")
        return
    if not (propositions or doublons):
        print("Rien à appliquer.")
        return
    ch = Path(a.inventaire)
    copie = ch.with_name(ch.stem + ".avant_chemins.csv")
    if not copie.exists():
        copie.write_bytes(ch.read_bytes())
    chg_fs = {i: nv for i, _, nv, _ in propositions}
    chg_dd = {i: nv for i, _, nv, _ in doublons}
    # quand l'original change de chemin, les doublons qui le désignaient le suivent
    renomme = {ancien: nv for _, ancien, nv, _ in propositions}
    for r in rows:
        if r["id"] in chg_fs:
            r["fichier_source"] = chg_fs[r["id"]]
        if r["id"] in chg_dd:
            r["doublon_de"] = chg_dd[r["id"]]
        elif r.get("doublon_de") in renomme:
            r["doublon_de"] = renomme[r["doublon_de"]]
    tmp = ch.with_name(ch.name + ".tmp")
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, ch)
    print(f"Inventaire corrigé : {ch.name} (copie d'origine : {copie.name}). "
          f"Relancez : python scripts/charger_doc.py --ressources {a.ressources} --dry-run")


if __name__ == "__main__":
    main()