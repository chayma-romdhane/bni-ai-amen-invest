#!/usr/bin/env python3
"""classer_inconnus.py : classe les documents au statut « inconnu » par nombre de citations.

But : savoir quels textes qualifier (en vigueur, modifié, abrogé) en premier. Un texte cité par beaucoup
d'autres textes du corpus compte plus qu'un texte que personne ne cite.

Entrées
  - l'inventaire (colonnes id, statut_connu, doublon_de, fichier_source, titre…) ;
  - le CSV de relations écrit par extraire_relations.py (colonnes source_id, cible_id, relation, sens…).

Ce que le script compte, pour chaque document dont statut_connu = inconnu (hors doublons exacts, qui ne sont
pas chargés) :
  - nb_citants  : nombre de DOCUMENTS DIFFÉRENTS qui le citent (critère du classement) ;
  - nb_mentions : nombre total de relations qui le visent (départage les ex æquo) ;
  - nb_abroge, nb_modifie : textes qui agissent sur lui (« X abroge ce texte en entier » ; « X modifie ce texte »,
    y compris une abrogation de quelques articles seulement), avec le sens de la relation pris en compte (une
    relation « entrante » agit sur le texte LU, pas sur le texte cité) ;
  - piste : suggestion à vérifier, jamais une décision.
Ne sont pas comptées : les traductions (traduction_de : ce n'est pas une citation), les citations d'un texte
par lui-même, et les relations que la relecture a rejetées (valide = non).
Une citation d'un doublon exact est comptée pour l'original (celui qui est chargé).

Le script ne modifie ni l'inventaire, ni les relations, ni la base : il écrit un seul nouveau fichier.

Usage (depuis la racine du dépôt)
    python scripts/classer_inconnus.py --inventaire data/inventaire_corpus_complet.csv \\
        --relations data/relations_candidates_complet.csv --sortie data/inconnus_par_citations.csv \\
        --fiche data/fiche_qualification.md --seuil 10
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

NON = {"non", "n", "no", "faux", "false", "0", "refuse", "refusé"}
COLONNES = ["rang", "id", "titre", "type", "numero", "date_texte", "langue", "type_corpus", "dossier_cible",
            "nb_citants", "nb_mentions", "nb_abroge", "nb_modifie", "piste", "citants", "a_verifier",
            "fichier_source"]


def lire_csv(chemin):
    brut = Path(chemin).read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        sys.exit(f"⛔ {chemin} n'est pas en UTF-8 (enregistré depuis Excel ?).")
    lignes = texte.splitlines()
    entete = lignes[0] if lignes else ""
    return list(csv.DictReader(lignes, delimiter=";" if entete.count(";") >= entete.count(",") else ","))


def originaux(rows):
    """id d'un doublon exact -> id de l'original chargé (même fichier que doublon_de)."""
    par_fichier = {}
    for r in rows:
        actuel = par_fichier.get(r["fichier_source"])
        if actuel is None or (actuel.get("doublon_de") and not r.get("doublon_de")):
            par_fichier[r["fichier_source"]] = r
    alias = {}
    for r in rows:
        if r.get("doublon_de"):
            orig = par_fichier.get(r["doublon_de"])
            if orig and orig["id"] != r["id"]:
                alias[r["id"]] = orig["id"]
    return alias


def effet(rel):
    """Effet d'une relation sur le texte affecté : « abroge », « modifie » ou None. Même règle que
    statut_depuis() d'extraire_relations.py : une abrogation PARTIELLE (quelques articles) est une modification ;
    un remplacement n'abroge que s'il est de confiance haute."""
    type_rel, portee = (rel.get("relation") or "").strip(), (rel.get("portee") or "").strip()
    if type_rel == "abroge":
        return "modifie" if portee == "partielle" else "abroge"
    if type_rel == "remplace":
        return "abroge" if (rel.get("confiance") or "").strip() == "haute" else "modifie"
    if type_rel == "modifie":
        return "modifie"
    return None


def ids(valeur):
    """« D0118|D0119 » -> ['D0118', 'D0119'] ; vide -> []."""
    return [i.strip() for i in (valeur or "").split("|") if i.strip()]


def compter(rows, relations):
    """-> {id: dict(citants=set, mentions=int, abroge=set, modifie=set)} pour tous les ids cités."""
    alias = originaux(rows)
    stats = defaultdict(lambda: {"citants": set(), "mentions": 0, "abroge": set(), "modifie": set(), "preuves": []})
    for rel in relations:
        if (rel.get("valide") or "").strip().lower() in NON:
            continue
        type_rel = (rel.get("relation") or "").strip()
        if type_rel == "traduction_de":
            continue
        # une relation peut viser plusieurs ids à la fois (« D0118|D0119 » : un texte et sa traduction)
        sources = [alias.get(i, i) for i in ids(rel.get("source_id"))]
        cibles = [alias.get(i, i) for i in ids(rel.get("cible_id"))]
        entrante = (rel.get("sens") or "").strip() == "entrante"
        for source in sources:
            for cible in cibles:
                if source == cible:
                    continue
                s = stats[cible]
                s["citants"].add(source)
                s["mentions"] += 1
                # sortante : source agit sur cible. entrante : cible agit sur source (le texte lu est affecté).
                affecte, agit = (source, cible) if entrante else (cible, source)
                if effet(rel):
                    stats[affecte][effet(rel)].add(agit)
                    stats[affecte]["preuves"].append({
                        "par": agit, "effet": effet(rel), "relation": type_rel,
                        "portee": (rel.get("portee") or "").strip(), "articles": (rel.get("articles_cibles") or "").strip(),
                        "confiance": (rel.get("confiance") or "").strip(), "pages": (rel.get("pages") or "").strip(),
                        "a_valider": (rel.get("a_valider") or "").strip(), "extrait": (rel.get("extrait") or "").strip()})
    return stats


def piste(s):
    if s["abroge"]:
        return f"abrogé en entier ? (par {', '.join(sorted(s['abroge'])[:3])}) : à vérifier"
    if s["modifie"]:
        return f"modifié ? (par {', '.join(sorted(s['modifie'])[:3])}) : à vérifier"
    if s["citants"]:
        return "cité sans effet détecté : chercher s'il a été modifié depuis"
    return "jamais cité : priorité faible"


def classer(rows, relations):
    stats = compter(rows, relations)
    vide = {"citants": set(), "mentions": 0, "abroge": set(), "modifie": set(), "preuves": []}
    out = []
    for r in rows:
        if (r.get("statut_connu") or "").strip() != "inconnu" or r.get("doublon_de"):
            continue
        s = stats.get(r["id"], vide)
        out.append({"id": r["id"], "titre": r.get("titre", ""), "type": r.get("type", ""),
                    "numero": r.get("numero", ""), "date_texte": r.get("date_texte", ""),
                    "langue": r.get("langue", ""), "type_corpus": r.get("type_corpus", ""),
                    "dossier_cible": r.get("dossier_cible", ""), "nb_citants": len(s["citants"]),
                    "nb_mentions": s["mentions"], "nb_abroge": len(s["abroge"]), "nb_modifie": len(s["modifie"]),
                    "piste": piste(s), "citants": ",".join(sorted(s["citants"])[:5]), "_preuves": s["preuves"],
                    "a_verifier": r.get("a_verifier", ""), "fichier_source": r.get("fichier_source", "")})
    out.sort(key=lambda x: (-x["nb_citants"], -x["nb_mentions"], x["id"]))
    for n, x in enumerate(out, 1):
        x["rang"] = n
    return out


ORDRE_CONFIANCE = {"haute": 0, "moyenne": 1, "faible": 2}
MAX_PREUVES = 15


def cellule(texte, limite=300):
    """Texte sûr pour une cellule de tableau Markdown."""
    texte = " ".join((texte or "").split()).replace("|", "/")
    return texte if len(texte) <= limite else texte[:limite].rstrip() + "…"


def fiche_markdown(lignes, rows, seuil):
    """Fiche de qualification des textes cités au moins `seuil` fois : pour chacun, les phrases extraites des PDF
    qui disent qu'un autre texte l'abroge ou le modifie, et les lignes à remplir par la personne qui décide."""
    titres = {r["id"]: r.get("titre", "") for r in rows}
    retenus = [x for x in lignes if x["nb_citants"] >= seuil]
    sortie = [f"# Fiche de qualification : textes au statut inconnu cités au moins {seuil} fois",
              "",
              f"{len(retenus)} textes. Les propositions viennent d'une lecture automatique des PDF : ce sont des pistes, pas "
              "des décisions. Pour chaque texte, relire la phrase du texte qui agit (colonne Phrase), puis remplir les "
              "trois lignes « Décision ». En cas de doute, laisser « inconnu ».", ""]
    for x in retenus:
        cite = (f"- Cité par {x['nb_citants']} textes ({x['nb_mentions']} mentions) | langue : {x['langue']} | "
                f"date : {x['date_texte'] or 'non renseignée'} | fichier : `{x['fichier_source']}`")
        sortie += [f"## {x['rang']}. {x['id']} : {x['titre']}", "", cite, f"- Piste automatique : {x['piste']}", ""]
        preuves = sorted(x["_preuves"], key=lambda p: (ORDRE_CONFIANCE.get(p["confiance"], 3), p["par"]))
        if preuves:
            sortie += ["| Par | Titre du texte qui agit | Effet | Portée | Articles | Confiance | Page | À valider | Phrase |",
                       "|---|---|---|---|---|---|---|---|---|"]
            for p in preuves[:MAX_PREUVES]:
                sortie.append(f"| {p['par']} | {cellule(titres.get(p['par'], ''), 70)} | {p['relation']} ({p['effet']}) | "
                              f"{p['portee'] or '?'} | {cellule(p['articles'], 40)} | {p['confiance']} | {p['pages']} | "
                              f"{p['a_valider']} | {cellule(p['extrait'])} |")
            if len(preuves) > MAX_PREUVES:
                sortie.append(f"\n(+ {len(preuves) - MAX_PREUVES} autres relations dans le CSV de relations)")
            sortie.append("")
        else:
            aucune = ("Aucune relation d'effet détectée : ce texte est cité mais aucun texte du corpus ne dit le "
                      "modifier ou l'abroger (cela ne prouve pas qu'il est en vigueur).")
            sortie += [aucune, ""]
        decision = ["Décision :", "- statut_connu : ______ (en_vigueur / modifie / abroge / inconnu)",
                    "- date d'effet : ______", "- source de la décision (texte, article, lien officiel) : ______", ""]
        sortie += decision
    return "\n".join(sortie)


def ecrire(chemin, lignes):
    try:
        with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
            w.writeheader()
            w.writerows([{c: x[c] for c in COLONNES} for x in lignes])
    except PermissionError:
        sys.exit(f"⛔ Impossible d'écrire {chemin} : le fichier est ouvert dans Excel ? Fermez-le et relancez.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Classe les documents au statut inconnu par nombre de citations.")
    ap.add_argument("--inventaire", required=True)
    ap.add_argument("--relations", required=True, help="CSV écrit par extraire_relations.py")
    ap.add_argument("--sortie", default="data/inconnus_par_citations.csv")
    ap.add_argument("--top", type=int, default=20, help="nombre de lignes affichées (défaut 20)")
    ap.add_argument("--fiche", help="écrit aussi une fiche de qualification (Markdown) pour les textes les plus cités")
    ap.add_argument("--seuil", type=int, default=10, help="nombre minimal de citants pour la fiche (défaut 10)")
    args = ap.parse_args(argv)
    rows, relations = lire_csv(args.inventaire), lire_csv(args.relations)
    for col in ("id", "statut_connu", "fichier_source"):
        if rows and col not in rows[0]:
            sys.exit(f"⛔ colonne « {col} » absente de {args.inventaire}")
    for col in ("source_id", "cible_id", "relation"):
        if relations and col not in relations[0]:
            sys.exit(f"⛔ colonne « {col} » absente de {args.relations} (fichier d'extraire_relations.py ?)")
    lignes = classer(rows, relations)
    ecrire(args.sortie, lignes)
    if args.fiche:
        try:
            Path(args.fiche).write_text(fiche_markdown(lignes, rows, args.seuil), encoding="utf-8")
        except PermissionError:
            sys.exit(f"⛔ Impossible d'écrire {args.fiche} : le fichier est ouvert ailleurs ? Fermez-le et relancez.")
    cites = sum(1 for x in lignes if x["nb_citants"])
    print(f"{len(lignes)} documents au statut inconnu | cités au moins une fois : {cites} | jamais cités : "
          f"{len(lignes) - cites}  ->  {args.sortie}")
    for seuil in (1, 2, 5, 10):
        print(f"  cités par au moins {seuil} document(s) différent(s) : {sum(1 for x in lignes if x['nb_citants'] >= seuil)}")
    if args.fiche:
        print(f"Fiche de qualification ({sum(1 for x in lignes if x['nb_citants'] >= args.seuil)} textes) -> {args.fiche}")
    print(f"\nLes {min(args.top, len(lignes))} plus cités :")
    for x in lignes[:args.top]:
        print(f"  {x['rang']:>3}. {x['id']}  {x['nb_citants']:>3} citants / {x['nb_mentions']:>3} mentions  "
              f"{x['titre'][:60]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())