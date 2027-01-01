#!/usr/bin/env python3
"""charger_doc.py : charge le corpus (inventaire.csv + PDF) dans MinIO et dans PostgreSQL.

Ce que fait le script
  1. Lit data/inventaire.csv (UTF-8, séparateur « ; ») et VÉRIFIE tout avant d'écrire quoi que ce soit :
     champs obligatoires, valeurs de statut et de langue acceptées par la base, dates, fichiers présents,
     empreinte du fichier (les 16 premiers caractères du sha256 de l'inventaire doivent correspondre).
     À la moindre erreur il s'arrête et liste TOUTES les erreurs : rien n'est chargé à moitié.
  2. Envoie chaque PDF dans MinIO : clé = « <dossier_cible>/<id>_<nom_stable> ». Un fichier déjà présent
     avec la même taille n'est pas renvoyé.
  3. Insère les lignes dans la table `documents` en UNE transaction (tout ou rien). L'id de l'inventaire
     (D0001…) est conservé tel quel : il ne change jamais.

Règles
  - Les doublons exacts (colonne doublon_de) ne sont pas chargés : sha256 est UNIQUE en base. Ils restent
    dans l'inventaire, qui indique de quel fichier ils sont la copie.
  - Relancer le script est sans danger : un id déjà chargé avec le même fichier est simplement sauté.
    Un id déjà chargé avec un AUTRE fichier (sha256 différent) est une erreur, jamais un écrasement.
  - Les métadonnées d'un document déjà chargé ne changent qu'avec --maj (titre, numéro, date, autorité,
    domaine, langue, statut, type_corpus, url). Le fichier et le sha256 ne sont jamais modifiés.
  - Les passages (découpage du texte) ne sont PAS chargés ici : c'est l'étape d'ingestion, plus tard.
  - Les PDF scannés sont chargés comme les autres (ils seront passés à l'OCR plus tard).

Configuration (fichier .env à la racine du dépôt, ou variables d'environnement)
  POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB, POSTGRES_HOST (localhost), POSTGRES_PORT (5432)
  MINIO_ENDPOINT (localhost:9000), MINIO_ROOT_USER, MINIO_ROOT_PASSWORD, MINIO_BUCKET (corpus),
  MINIO_SECURE (false)

Usage (depuis la racine du dépôt, avec le venv qui contient psycopg, minio et python-dotenv)
    pip install -r scripts/requirements.txt
    python scripts/charger_doc.py --ressources "C:\\chemin\\vers\\ressources" --dry-run   # vérifie seulement
    python scripts/charger_doc.py --ressources "C:\\chemin\\vers\\ressources"             # charge tout
    python scripts/charger_doc.py --ressources ... --ids D0001,D0002                      # quelques documents
    python scripts/charger_doc.py --ressources ... --pilote                               # le corpus pilote
    python scripts/charger_doc.py --ressources ... --maj                                  # met à jour statuts, titres…
"""
import argparse
import csv
import hashlib
import os
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]

STATUTS = {"en_vigueur", "modifie", "abroge", "inconnu"}      # enum statut_document
LANGUES = {"fr", "ar", "fr/ar"}                                 # enum langue_document (migration 003)
RE_ID = re.compile(r"^D\d{4,}$")
RE_DATE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
# « 2009-02-09 » ou « 2009-02-09 00:00:00 » (horodatage à minuit, tel que l'écrivent Excel ou pandas)
RE_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:[ T]00:00(?::00)?)?$")
RE_ANNEE = re.compile(r"^\d{4}$")
TYPES_CORPUS = {"juridique", "fiscal", "fiscal et juridique"}  # enum type_corpus (migration 007)
# colonnes mises à jour par --maj ; les types enum sont comparés en texte
CHAMPS_MAJ = ("titre", "numero", "date_publication", "date_texte", "autorite", "domaine", "langue",
              "statut_juridique", "type_corpus", "url_origine", "type")
CHAMPS_ENUM = {"langue", "statut_juridique", "type_corpus"}


def lp(p):
    """Chemin compatible Windows > 260 caractères."""
    p = str(Path(p).resolve())
    return "\\\\?\\" + p if os.name == "nt" and not p.startswith("\\\\?\\") else p


# ------------------------------------------------------------------ lecture et validation
def lire_inventaire(chemin):
    brut = Path(chemin).read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        sys.exit("⛔ L'inventaire n'est pas en UTF-8 (probablement enregistré depuis Excel) : les caractères "
                 "arabes y sont perdus. Régénérez-le avec construire_inventaire.py.")
    lignes = texte.splitlines()
    # L'inventaire est écrit tantôt avec « ; » (Excel français), tantôt avec « , » : on lit l'en-tête.
    entete = lignes[0] if lignes else ""
    return list(csv.DictReader(lignes, delimiter=";" if entete.count(";") > entete.count(",") else ","))


def lire_date(s):
    """« 09/02/2009 » ou « 2009-02-09 » -> date ; vide ou année seule (« 2016 ») -> None ;
    autre chose -> ValueError. Une année seule n'est jamais transformée en 1er janvier : on n'invente pas de date."""
    s = (s or "").strip()
    if not s or RE_ANNEE.match(s):
        return None
    m = RE_DATE.match(s)
    if m:
        j, mo, a = map(int, m.groups())
        return date(a, mo, j)
    m = RE_ISO.match(s)
    if m:
        return date(*map(int, m.groups()))
    raise ValueError(f"date illisible « {s} » (attendu jj/mm/aaaa)")


def date_texte_partielle(s, d):
    """Valeur de documents.date_texte (aaaa, aaaa-mm ou aaaa-mm-jj) : la date complète si on l'a, sinon l'année
    seule telle qu'écrite dans l'inventaire, sinon None. d = résultat de lire_date(s)."""
    if d is not None:
        return d.isoformat()
    s = (s or "").strip()
    return s if RE_ANNEE.match(s) else None


def sha256_fichier(chemin):
    h = hashlib.sha256()
    with open(lp(chemin), "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def meme_empreinte(a, b):
    """Deux empreintes sha256 sont les mêmes si elles coïncident sur la longueur de la plus courte
    (l'inventaire d'origine en garde 16 caractères, les nouvelles lignes les 64)."""
    a, b = (a or "").strip().lower(), (b or "").strip().lower()
    n = min(len(a), len(b))
    return n >= 16 and a[:n] == b[:n]


def cle_objet(r):
    return f"{r['dossier_cible'].strip().strip('/')}/{r['id']}_{r['nom_stable'].strip()}"


def preparer(rows, ressources, ignorer_absents=False, verifier_empreinte=True, selection=None, avertissements=None):
    """-> (documents à charger, doublons ignorés, absents ignorés, erreurs). Aucune écriture.
    selection : ensemble d'ids à traiter (None = tout l'inventaire)."""
    erreurs, docs, doublons, absents = [], [], [], []
    # Deux lignes peuvent partager le même fichier (page FR et page AR du même PDF) : l'original est la
    # ligne qui n'est pas elle-même un doublon, jamais le doublon lui-même.
    par_fichier = {}
    for r in rows:
        actuel = par_fichier.get(r["fichier_source"])
        if actuel is None or (actuel.get("doublon_de") and not r.get("doublon_de")):
            par_fichier[r["fichier_source"]] = r
    vus = Counter(r["id"] for r in rows)
    for i, n in vus.items():
        if n > 1:
            erreurs.append(f"{i} : id présent {n} fois dans l'inventaire")
    for r in rows:
        i = r.get("id", "?")
        if selection is not None and i not in selection:
            continue
        if r.get("doublon_de"):
            orig = par_fichier.get(r["doublon_de"])
            if not orig:
                erreurs.append(f"{i} : doublon_de « {r['doublon_de']} » ne correspond à aucun fichier de l'inventaire")
            elif not meme_empreinte(orig["sha256"], r["sha256"]):
                erreurs.append(f"{i} : marqué doublon de {orig['id']} mais l'empreinte diffère")
            elif orig.get("doublon_de"):
                erreurs.append(f"{i} : doublon d'un fichier ({orig['id']}) lui-même marqué doublon")
            else:
                doublons.append((i, orig["id"]))
            continue
        e = []
        if not RE_ID.match(i):
            e.append(f"id « {i} » invalide (attendu D0001…)")
        for c in ("titre", "domaine", "nom_stable", "dossier_cible", "fichier_source"):
            if not (r.get(c) or "").strip():
                e.append(f"{c} vide")
        statut, langue = (r.get("statut_connu") or "").strip(), (r.get("langue") or "").strip()
        if statut not in STATUTS:
            e.append(f"statut_connu « {statut} » invalide (valeurs : {', '.join(sorted(STATUTS))})")
        if langue not in LANGUES:
            e.append(f"langue « {langue} » invalide (valeurs : {', '.join(sorted(LANGUES))})")
        type_corpus = (r.get("type_corpus") or "").strip()
        if type_corpus and type_corpus not in TYPES_CORPUS:
            e.append(f"type_corpus « {type_corpus} » invalide (valeurs : {', '.join(sorted(TYPES_CORPUS))})")
        elif not type_corpus and avertissements is not None:
            avertissements["type_corpus vide : le document ne sera visible d'aucun agent filtré par type_corpus"] += 1
        try:
            d = lire_date(r.get("date_texte"))
            if d is None and avertissements is not None and RE_ANNEE.match((r.get("date_texte") or "").strip()):
                avertissements["année seule dans date_texte : date_publication laissée vide"] += 1
        except ValueError as ex:
            d = None
            e.append(str(ex))
        fichier = Path(ressources) / r.get("fichier_source", "")
        sha, absent = None, False
        if not Path(lp(fichier)).is_file():
            if ignorer_absents:
                absent = True            # les métadonnées sont tout de même vérifiées
            else:
                e.append(f"fichier introuvable : {r.get('fichier_source')}")
        elif verifier_empreinte:
            sha = sha256_fichier(fichier)
            if not meme_empreinte(sha, r.get("sha256")):
                e.append("le fichier a changé depuis l'inventaire (empreinte différente) : relancer construire_inventaire.py")
        if e:
            erreurs.append(f"{i} ({r.get('fichier_source', '')[-60:]}) : " + " ; ".join(e))
            continue
        if absent:
            absents.append(i)
            continue
        docs.append(dict(
            id=i, titre=r["titre"].strip(), numero=(r.get("numero") or "").strip() or None, date_publication=d,
            date_texte=date_texte_partielle(r.get("date_texte"), d), type_corpus=type_corpus or None,
            autorite=(r.get("autorite") or "").strip() or None, domaine=r["domaine"].strip(), langue=langue,
            statut_juridique=statut, url_origine=(r.get("url_officielle") or "").strip() or None,
            type=(r.get("type") or "").strip() or None, sha256=sha,
            chemin_fichier=cle_objet(r), _fichier=fichier))
    # deux documents de l'inventaire ne peuvent pas avoir la même clé MinIO ni le même sha256
    for champ, nom in (("chemin_fichier", "clé MinIO"), ("sha256", "sha256")):
        for v, n in Counter(d[champ] for d in docs if d[champ]).items():
            if n > 1:
                erreurs.append(f"{nom} en double ({n} documents) : {v}")
    return docs, doublons, absents, erreurs


# ------------------------------------------------------------------ MinIO et PostgreSQL
def config():
    from dotenv import load_dotenv
    load_dotenv(RACINE / ".env")
    g = os.environ.get
    return dict(
        pg=dict(host=g("POSTGRES_HOST", "localhost"), port=int(g("POSTGRES_PORT", "5432")),
                user=g("POSTGRES_USER", "postgres"), password=g("POSTGRES_PASSWORD", ""),
                dbname=g("POSTGRES_DB", "postgres")),
        minio=dict(endpoint=g("MINIO_ENDPOINT", "localhost:9000"),
                   access_key=g("MINIO_ROOT_USER") or g("MINIO_ACCESS_KEY", ""),
                   secret_key=g("MINIO_ROOT_PASSWORD") or g("MINIO_SECRET_KEY", ""),
                   secure=g("MINIO_SECURE", "false").lower() in ("1", "true", "oui"), bucket=g("MINIO_BUCKET", "corpus")))


def envoyer_minio(docs, cfg):
    """Envoie les fichiers absents de MinIO. Ne remplace JAMAIS un objet existant de taille différente
    (erreur). -> (envoyés, déjà présents)."""
    from minio import Minio
    from minio.error import S3Error
    m = cfg["minio"]
    client = Minio(m["endpoint"], access_key=m["access_key"], secret_key=m["secret_key"], secure=m["secure"])
    if not client.bucket_exists(m["bucket"]):
        client.make_bucket(m["bucket"])
        print(f"  bucket « {m['bucket']} » créé")
    envoyes = presents = 0
    for n, d in enumerate(docs, 1):
        taille = Path(lp(d["_fichier"])).stat().st_size
        try:
            st = client.stat_object(m["bucket"], d["chemin_fichier"])
            if st.size == taille:
                presents += 1
                continue
            raise SystemExit(f"⛔ {d['id']} : l'objet « {d['chemin_fichier']} » existe déjà dans MinIO avec une taille "
                             f"différente ({st.size} octets, fichier local : {taille}). Refus de l'écraser.")
        except S3Error as e:
            if e.code not in ("NoSuchKey", "NoSuchObject", "NotFound"):
                raise
        client.fput_object(m["bucket"], d["chemin_fichier"], lp(d["_fichier"]), content_type="application/pdf",
                           metadata={"sha256": d["sha256"], "document-id": d["id"]})
        envoyes += 1
        if envoyes % 25 == 0:
            print(f"  … {envoyes} fichiers envoyés ({n}/{len(docs)})")
    return envoyes, presents


def planifier(cur, docs):
    """Compare avec la base, sans rien écrire. -> (nouveaux, déjà chargés, erreurs)."""
    cur.execute("SELECT id, sha256 FROM documents")
    en_base = {r[0]: r[1].strip() for r in cur.fetchall()}
    sha_vers_id = {v: k for k, v in en_base.items()}
    erreurs, nouveaux, existants = [], [], []
    for d in docs:
        if d["id"] in en_base:
            if en_base[d["id"]] != d["sha256"]:
                erreurs.append(f"{d['id']} : déjà en base avec un AUTRE fichier (sha256 différent) : refus d'écraser")
            else:
                existants.append(d)
        elif d["sha256"] in sha_vers_id:
            erreurs.append(f"{d['id']} : ce fichier est déjà en base sous l'id {sha_vers_id[d['sha256']]}")
        else:
            nouveaux.append(d)
    return nouveaux, existants, erreurs


def inserer(cur, nouveaux, existants, maj):
    """Insère les nouveaux ; avec --maj, met à jour les métadonnées des autres. -> nombre mis à jour."""
    cols = ("id", "titre", "numero", "date_publication", "date_texte", "autorite", "domaine", "langue",
            "statut_juridique", "type_corpus", "url_origine", "type", "sha256", "chemin_fichier")
    sql = f"INSERT INTO documents ({', '.join(cols)}) VALUES ({', '.join('%(' + c + ')s' for c in cols)})"
    for d in nouveaux:
        cur.execute(sql, d)
    maj_n = 0
    if maj:
        sets = ", ".join(f"{c} = %({c})s" for c in CHAMPS_MAJ)
        for d in existants:
            lecture = ", ".join(f"{c}::text" if c in CHAMPS_ENUM else c for c in CHAMPS_MAJ)
            cur.execute(f"SELECT {lecture} FROM documents WHERE id = %s", (d["id"],))
            if tuple(cur.fetchone()) != tuple(d[c] for c in CHAMPS_MAJ):
                cur.execute(f"UPDATE documents SET {sets} WHERE id = %(id)s", d)
                maj_n += 1
    return maj_n


# ------------------------------------------------------------------ programme principal
def main(argv=None):
    ap = argparse.ArgumentParser(description="Charge le corpus dans MinIO et PostgreSQL.")
    ap.add_argument("--inventaire", default=str(RACINE / "data" / "inventaire.csv"))
    ap.add_argument("--ressources", required=True, help="dossier qui contient les PDF (colonne fichier_source)")
    ap.add_argument("--ids", help="seulement ces ids, séparés par des virgules (ex. D0001,D0002)")
    ap.add_argument("--pilote", action="store_true", help="seulement les documents avec pilote = oui")
    ap.add_argument("--dry-run", action="store_true", help="vérifie tout, n'écrit rien (ni MinIO ni base)")
    ap.add_argument("--maj", action="store_true", help="met à jour les métadonnées des documents déjà chargés")
    ap.add_argument("--ignorer-absents", action="store_true",
                    help="saute les documents dont le PDF est introuvable au lieu de s'arrêter")
    args = ap.parse_args(argv)

    rows = lire_inventaire(args.inventaire)
    selection = None
    if args.ids:
        selection = {x.strip() for x in args.ids.split(",") if x.strip()}
        inconnus = selection - {r["id"] for r in rows}
        if inconnus:
            sys.exit(f"⛔ ids absents de l'inventaire : {', '.join(sorted(inconnus))}")
    if args.pilote:
        pilote = {r["id"] for r in rows if r.get("pilote") == "oui"}
        selection = pilote if selection is None else selection & pilote

    print(f"Inventaire : {len(rows)} lignes"
          + (f", {len(selection)} sélectionnées" if selection is not None else "")
          + ". Vérification des fichiers et des métadonnées…")
    avert = Counter()
    docs, doublons, absents, erreurs = preparer(rows, args.ressources, args.ignorer_absents, selection=selection,
                                                avertissements=avert)
    if erreurs:
        print(f"\n⛔ {len(erreurs)} erreur(s). Rien n'a été chargé :")
        for e in erreurs:
            print("  -", e)
        print("\nCorrigez l'inventaire (ou corrections_manuelles.csv) puis relancez.")
        return 1
    stat = Counter(d["statut_juridique"] for d in docs)
    print(f"  OK : {len(docs)} documents à charger | {len(doublons)} doublons exacts ignorés | "
          f"{len(absents)} PDF absents ignorés")
    print("  statuts :", dict(stat.most_common()), "| langues :", dict(Counter(d["langue"] for d in docs).most_common()))
    print("  type_corpus :", dict(Counter(d["type_corpus"] or "vide" for d in docs).most_common()))
    for k, v in avert.items():
        print(f"  ⚠ {v} documents : {k}")
    if args.dry_run:
        print("\nMode --dry-run : rien n'a été écrit.")
        return 0

    import psycopg
    cfg = config()
    print(f"\nPostgreSQL ({cfg['pg']['host']}:{cfg['pg']['port']}/{cfg['pg']['dbname']}) : comparaison…")
    with psycopg.connect(**cfg["pg"]) as cx, cx.cursor() as cur:
        cur.execute("SELECT 1 FROM information_schema.columns WHERE table_name = 'documents' AND column_name = 'type'")
        if not cur.fetchone():
            raise SystemExit("⛔ La colonne documents.type n'existe pas : appliquez d'abord les migrations "
                             "(alembic upgrade head, migration 004).")
        nouveaux, existants, conflits = planifier(cur, docs)
        if conflits:
            raise SystemExit("⛔ Chargement annulé, rien n'a été écrit (ni en base ni dans MinIO) :\n  - "
                             + "\n  - ".join(conflits))
        print(f"  {len(nouveaux)} nouveaux documents, {len(existants)} déjà en base")
        print(f"MinIO ({cfg['minio']['endpoint']}, bucket « {cfg['minio']['bucket']} »)…")
        envoyes, presents = envoyer_minio(nouveaux + existants, cfg)   # les existants : objet manquant éventuel
        print(f"  {envoyes} fichiers envoyés, {presents} déjà présents")
        maj_n = inserer(cur, nouveaux, existants, args.maj)
        cx.commit()
    print(f"PostgreSQL : {len(nouveaux)} documents insérés" + (f", {maj_n} mis à jour" if args.maj else ""))
    if existants and not args.maj:
        print("  (métadonnées des documents déjà chargés inchangées ; --maj pour les mettre à jour)")
    return 0


if __name__ == "__main__":
    sys.exit(main())