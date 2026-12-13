"""Implémentations réelles des contrats « plateforme » (ai-service/contracts/plateforme.py).

Chaque classe remplace un bouchon de contracts/stubs.py en respectant le même Protocol :
le code appelant ne change pas, seul l'objet injecté change.
"""
import os

# LiteLLM : utiliser la table des prix embarquée dans la version installée (épinglée), sans
# téléchargement au démarrage. Doit être défini avant tout import de litellm.
os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")