#!/usr/bin/env python3
"""appliquer_statuts.py : écrit des statuts juridiques décidés (fichier de décisions) dans l'inventaire.

Le fichier de décisions est un CSV UTF-8 séparé par « ; » avec les colonnes  id ; statut_connu ; source
(source = d'où vient la décision : texte modificateur, article, lien officiel).

Garde-fous
  - SIMULATION par défaut : rien n'est écrit sans --appliquer.
  - --seulement PRÉFIXE : refuse toute ligne dont fichier_source ne commence pas par ce préfixe
    (ex. --seulement jibaya/ pour ne toucher que les textes jibaya).
  - un statut déjà qualifié (différent de « inconnu ») n'est JAMAIS écrasé, sauf --ecraser ;
  - un doublon exact (doublon_de rempli) n'est pas qualifié : il n'est pas chargé en base ;
  - statuts acceptés : en_vigueur, modifie, abroge, inconnu ;
  - avec --appliquer : sauvegarde de l'inventaire à côté (<nom>.avant_statuts_AAAAMMJJ-HHMM.csv), puis réécriture
    en UTF-8 avec BOM et séparateur « ; », toutes les autres colonnes inchangées ; statut_auto passe à « non »
    (décision humaine) et la source est ajoutée à la colonne remarques.
Ensuite, pour mettre la base à jour :  python scripts/charger_doc.py ... --maj

Usage (depuis la racine du dépôt)
    python scripts/appliquer_statuts.py --inventaire data/inventaire_corpus_complet.csv \\
        --decisions data/decisions_statuts_jibaya.csv --seulement jibaya/            # simulation
    python scripts/appliquer_statuts.py ... --appliquer                               # écrit
"""
import argparse
import csv
import shutil
import sys
from datetime import datetime
from pathlib import Path

STATUTS = {"en_vigueur", "modifie", "abroge", "inconnu"}


def lire(chemin):
    """-> (lignes, noms de colonnes). Séparateur « ; » ou « , » lu dans l'en-tête."""
    brut = Path(chemin).read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        sys.exit(f"⛔ {chemin} n'est pas en UTF-8 (enregistré depuis Excel ?).")
    lignes = texte.splitlines()
    entete = lignes[0] if lignes else ""
    lecteur = csv.DictReader(lignes, delimiter=";" if entete.count(";") >= entete.count(",") else ",")
    return list(lecteur), list(lecteur.fieldnames or [])


def preparer(rows, decisions, seulement="", ecraser=False):
    """-> (changements [(ligne, nouveau statut, source)], refus [texte], inchanges [texte]). Aucune écriture."""
    par_id = {r["id"]: r for r in rows}
    changements, refus, inchanges = [], [], []
    vus = set()
    for d in decisions:
        i, statut, source = (d.get("id") or "").strip(), (d.get("statut_connu") or "").strip(), (d.get("source") or "").strip()
        if i in vus:
            refus.append(f"{i} : présent plusieurs fois dans le fichier de décisions")
            continue
        vus.add(i)
        r = par_id.get(i)
        if r is None:
            refus.append(f"{i} : absent de l'inventaire")
        elif statut not in STATUTS:
            refus.append(f"{i} : statut « {statut} » invalide (valeurs : {', '.join(sorted(STATUTS))})")
        elif seulement and not (r.get("fichier_source") or "").startswith(seulement):
            refus.append(f"{i} : hors périmètre (fichier_source ne commence pas par « {seulement} ») : non modifié")
        elif r.get("doublon_de"):
            refus.append(f"{i} : doublon exact, non chargé en base : non qualifié")
        elif not source:
            refus.append(f"{i} : source de la décision vide")
        elif (r.get("statut_connu") or "").strip() == statut:
            inchanges.append(f"{i} : déjà « {statut} »")
        elif (r.get("statut_connu") or "").strip() not in ("", "inconnu") and not ecraser:
            refus.append(f"{i} : déjà qualifié « {r['statut_connu']} » : non écrasé (--ecraser pour forcer)")
        else:
            changements.append((r, statut, source))
    return changements, refus, inchanges


def appliquer(rows, changements):
    for r, statut, source in changements:
        r["statut_connu"] = statut
        if "statut_auto" in r:
            r["statut_auto"] = "non"
        if "remarques" in r:
            note = f"statut {statut} : {source}"
            r["remarques"] = f"{r['remarques']} | {note}" if (r.get("remarques") or "").strip() else note


def ecrire(chemin, rows, colonnes):
    try:
        with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=colonnes, delimiter=";")
            w.writeheader()
            w.writerows(rows)
    except PermissionError:
        sys.exit(f"⛔ Impossible d'écrire {chemin} : le fichier est ouvert dans Excel ? Fermez-le et relancez.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Écrit des statuts décidés dans l'inventaire (simulation par défaut).")
    ap.add_argument("--inventaire", required=True)
    ap.add_argument("--decisions", required=True, help="CSV « ; » : id, statut_connu, source")
    ap.add_argument("--seulement", default="", help="préfixe de fichier_source autorisé (ex. jibaya/)")
    ap.add_argument("--ecraser", action="store_true", help="remplace aussi un statut déjà qualifié")
    ap.add_argument("--appliquer", action="store_true", help="écrit réellement (sinon simulation)")
    args = ap.parse_args(argv)

    rows, colonnes = lire(args.inventaire)
    decisions, champs = lire(args.decisions)
    for col in ("id", "statut_connu", "source"):
        if col not in champs:
            sys.exit(f"⛔ colonne « {col} » absente de {args.decisions}")
    for col in ("id", "statut_connu", "fichier_source"):
        if col not in colonnes:
            sys.exit(f"⛔ colonne « {col} » absente de {args.inventaire}")
    changements, refus, inchanges = preparer(rows, decisions, args.seulement, args.ecraser)

    print(f"{len(decisions)} décisions : {len(changements)} à écrire, {len(inchanges)} déjà à jour, {len(refus)} refusées.")
    for r, statut, _ in changements:
        print(f"  {r['id']}  {(r.get('statut_connu') or 'vide'):>10} -> {statut:<10} {(r.get('titre') or '')[:60]}")
    for texte in inchanges + refus:
        print("  ⚠", texte)
    if refus:
        print("\n⛔ Des décisions sont refusées : corrigez le fichier de décisions ou retirez-les, puis relancez. "
              "Rien n'a été écrit.")
        return 1
    if not args.appliquer:
        print("\nSimulation : rien n'a été écrit. Ajoutez --appliquer pour écrire.")
        return 0
    if not changements:
        print("\nRien à écrire.")
        return 0
    sauvegarde = Path(args.inventaire).with_name(
        f"{Path(args.inventaire).stem}.avant_statuts_{datetime.now():%Y%m%d-%H%M}.csv")
    shutil.copy2(args.inventaire, sauvegarde)
    appliquer(rows, changements)
    ecrire(args.inventaire, rows, colonnes)
    print(f"\nInventaire mis à jour ({len(changements)} statuts). Sauvegarde : {sauvegarde}")
    print("Suite : python scripts/charger_doc.py ... --maj pour mettre la base à jour.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
