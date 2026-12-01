#!/usr/bin/env python3
"""Charge les relations entre textes dans la table `relations` (migration 005).

Entrée : un CSV issu de extraire_relations.py (relations_candidates.csv ou data/relations_pilote.csv).
Règle de sélection (à lire attentivement) :
  - une ligne est chargée comme VALIDÉE si la colonne `valide` vaut oui ;
  - une ligne dont `a_valider` vaut « non » (cite, concerne, renvoie_a, applique, traduction_de : elles ne
    changent aucun statut) est chargée comme validée automatiquement, sauf avec --strict ;
  - une ligne `a_valider = oui` (abroge, remplace, modifie, exception_de) dont `valide` est vide n'est PAS
    chargée : elle attend une relecture humaine. Une valeur `non` dans `valide` la rejette.
Orientation : en base, une arête se lit toujours « source agit sur cible ». Une relation « entrante » du CSV
(le texte cité agit sur le texte lu : annotation d'une version consolidée) est donc retournée.
Rejouable sans danger : une relation déjà en base n'est jamais dupliquée (ON CONFLICT DO NOTHING).

Usage :
    python scripts/charger_relations.py data/relations_pilote.csv --dry-run
    python scripts/charger_relations.py data/relations_pilote.csv --valide-par "Prénom Nom"
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

TYPES = ("modifie", "abroge", "remplace", "applique", "renvoie_a", "exception_de", "cite", "concerne", "traduction_de")
OUI = {"oui", "o", "yes", "y", "ok", "vrai", "true", "1", "x", "valide", "validé"}
NON = {"non", "n", "no", "faux", "false", "0", "refuse", "refusé"}


def lire(chemin):
    brut = Path(chemin).read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        sys.exit("⛔ Le CSV n'est pas en UTF-8 (enregistré depuis Excel ?) : exportez en « CSV UTF-8 ».")
    return list(csv.DictReader(texte.splitlines(), delimiter=";"))


def preparer(rows, ids_connus, strict=False):
    """-> (relations à charger, rejets {raison: nombre}). Aucune écriture."""
    out, rejets = [], Counter()
    for n, r in enumerate(rows, 2):
        typ = (r.get("relation") or "").strip()
        if typ not in TYPES:
            rejets[f"type inconnu « {typ} » (ligne {n})"] += 1
            continue
        v, a = (r.get("valide") or "").strip().lower(), (r.get("a_valider") or "").strip().lower()
        if v in NON:
            rejets["rejetée à la relecture (valide = non)"] += 1
            continue
        if v in OUI:
            validee = True
        elif a == "non" and not strict:
            validee = True                              # n'influence aucun statut : validée automatiquement
        else:
            rejets["en attente de relecture (colonne valide vide)"] += 1
            continue
        lu = (r.get("source_id") or "").strip()
        if lu not in ids_connus:
            rejets[f"document source inconnu en base ({lu or 'vide'})"] += 1
            continue
        cibles = [c for c in (r.get("cible_id") or "").split("|") if c] or [None]
        for c in cibles:
            if c is not None and c not in ids_connus:
                rejets[f"document cible inconnu en base ({c})"] += 1
                continue
            cite = (r.get("cible_cite") or "").strip() or None
            if (r.get("sens") or "sortante").strip() == "entrante":      # le texte cité agit sur le texte lu
                src, src_c, cib, cib_c = c, (cite if c is None else None), lu, None
            else:
                src, src_c, cib, cib_c = lu, None, c, (cite if c is None else None)
            if src and cib and src == cib:
                continue
            out.append(dict(source_id=src, source_citee=src_c, cible_id=cib, cible_citee=cib_c, type=typ,
                            portee=(r.get("portee") or "").strip() or None, articles=(r.get("articles_cibles") or "").strip() or None,
                            confiance=(r.get("confiance") or "").strip(), origine=(r.get("origine") or "texte").strip(),
                            extrait=(r.get("extrait") or "").strip() or None, pages=(r.get("pages") or "").strip() or None,
                            validee=validee))
    return out, rejets


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--valide-par", default="", help="nom de la personne qui a relu (écrit en base)")
    ap.add_argument("--strict", action="store_true", help="ne charger que les lignes dont valide = oui")
    ap.add_argument("--dry-run", action="store_true", help="contrôle sans écrire (ni connexion à la base)")
    args = ap.parse_args(argv)
    rows = lire(args.csv)
    sys.path.insert(0, str(Path(__file__).resolve().parent))

    if args.dry_run:
        ids = {(r.get("source_id") or "").strip() for r in rows} | {c for r in rows for c in (r.get("cible_id") or "").split("|") if c}
        note = " (ids non vérifiés en base)"
    else:
        import psycopg
        from charger_doc import config
        cfg = config()
        with psycopg.connect(**cfg["pg"]) as cx, cx.cursor() as cur:
            cur.execute("SELECT id FROM documents")
            ids = {x[0] for x in cur.fetchall()}
        note = ""
    rels, rejets = preparer(rows, ids, args.strict)
    print(f"{len(rows)} lignes lues -> {len(rels)} relations à charger{note}")
    print("  par type :", dict(Counter(r["type"] for r in rels).most_common()))
    for k, v in rejets.most_common():
        print(f"  non chargées : {v} × {k}")
    if args.dry_run:
        print("\nMode --dry-run : rien n'a été écrit.")
        return 0
    cols = ("source_id", "source_citee", "cible_id", "cible_citee", "type", "portee", "articles", "confiance", "origine",
            "extrait", "pages", "validee")
    sql = (f"INSERT INTO relations ({', '.join(cols)}, validee_par, validee_le) VALUES "
           f"({', '.join('%(' + c + ')s' for c in cols)}, %(par)s, CASE WHEN %(validee)s THEN now() END) "
           "ON CONFLICT DO NOTHING")
    with psycopg.connect(**cfg["pg"]) as cx, cx.cursor() as cur:
        avant = cur.execute("SELECT count(*) FROM relations").fetchone()[0]
        for r in rels:
            cur.execute(sql, dict(r, par=args.valide_par or None))
        apres = cur.execute("SELECT count(*) FROM relations").fetchone()[0]
        cx.commit()
    print(f"PostgreSQL : {apres - avant} relations insérées, {len(rels) - (apres - avant)} déjà présentes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
