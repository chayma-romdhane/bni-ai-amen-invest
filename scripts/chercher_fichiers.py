"""Cherche des PDF par morceau de nom dans le dossier ressources (chemins longs, accents et arabe acceptes).
Usage : python chercher_fichiers.py DOSSIER_RESSOURCES motif1 [motif2 ...]"""
import hashlib
import os
import sys
import unicodedata


def norm(s):
    s = unicodedata.normalize("NFD", s.casefold())
    return "".join(c for c in s if not unicodedata.combining(c))


racine = os.path.abspath(sys.argv[1])
motifs = [norm(m) for m in sys.argv[2:]]
base = "\\\\?\\" + racine if os.name == "nt" else racine
trouves = {m: [] for m in motifs}
for dossier, _, fichiers in os.walk(base):
    for f in fichiers:
        n = norm(f)
        for m in motifs:
            if m in n:
                trouves[m].append(os.path.join(dossier, f))
for m in motifs:
    print(f"=== motif « {m} » : {len(trouves[m])} fichier(s)")
    for chemin in trouves[m]:
        h = hashlib.sha256()
        with open(chemin, "rb") as fh:
            for bloc in iter(lambda: fh.read(1 << 20), b""):
                h.update(bloc)
        rel = os.path.relpath(chemin, base).replace("\\", "/")
        print(f"  {rel}\n    {os.path.getsize(chemin) // 1024} Ko | sha256 {h.hexdigest()[:16]}")
