"""Appel de test réel de la passerelle LLM.

Usage, depuis ai-service/ :
    python -m plateforme.essai_llm

Envoie deux fois la même question FICTIVE au modèle « rapide » : le premier appel passe par
l'API et a un coût, le second vient du cache Redis. Les deux apparaissent dans journal_audit.
"""
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]

QUESTION = (
    "Réponds par un seul mot, « juridique » ou « fiscal ». "
    "Question : quel est le taux de la retenue à la source sur les dividendes ?"
)


def charger_env(chemin: Path = RACINE / ".env") -> None:
    """Lit le .env de la racine (CLE=valeur) sans écraser les variables déjà définies."""
    if not chemin.exists():
        return
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if ligne and not ligne.startswith("#") and "=" in ligne:
            cle, valeur = ligne.split("=", 1)
            os.environ.setdefault(cle.strip(), valeur.strip())


def main() -> None:
    charger_env()
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("GEMINI_API_KEY absente : l'ajouter dans le fichier .env à la racine du dépôt.")

    from plateforme.audit import AuditPostgres, dsn_depuis_env
    from plateforme.llm import CacheRedis, PasserelleLLM

    audit = AuditPostgres(dsn_depuis_env())
    cache = CacheRedis(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))
    passerelle = PasserelleLLM(audit, cache=cache)
    print(f"Modèles : {passerelle.modeles}\n")

    for numero in (1, 2):
        r = passerelle.generer("essai", [{"role": "user", "content": QUESTION}])
        print(f"Appel {numero} : « {r.texte.strip()} »")
        print(f"  modèle={r.modele}  jetons={r.jetons_entree}+{r.jetons_sortie}  "
              f"coût={r.cout_usd:.8f} $  durée={r.duree_ms} ms  cache={r.depuis_cache}")

    print("\nDernières entrées llm.appel du journal d'audit :")
    for e in audit.lister(action="llm.appel", limite=2):
        d = e.details
        print(f"  {e.horodatage:%Y-%m-%d %H:%M:%S}  {d['modele']}  coût={d['cout_usd']} $  "
              f"théorique={d['cout_theorique']}  cache={d['depuis_cache']}")


if __name__ == "__main__":
    main()