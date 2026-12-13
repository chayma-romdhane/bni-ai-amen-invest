"""Passerelle LLM unique: routage par tâche, cache Redis, coût, journal d'audit.

Tous les appels aux modèles passent par `PasserelleLLM.generer` : aucun agent n'appelle LiteLLM
ou un fournisseur directement.

Règles :
- seuls les textes officiels publics et les questions sont envoyés à l'API externe ;
- en offre gratuite (Gemini), uniquement des questions de test fictives : le fournisseur peut
  réutiliser les données ;
- le LLM ne calcule aucun montant fiscal : la passerelle ne fait que transmettre.

Configuration : ai-service/config/llm.yaml (alias -> modèle, replis, tâche -> alias).

Variables d'environnement (fichier .env, jamais dans le code) :
- GEMINI_API_KEY 
- LLM_MODELE_<ALIAS>   surcharge du modèle d'un alias
- LLM_OFFRE            « gratuite » (défaut) ou « payante » : le coût affiché est théorique en gratuit
- REDIS_URL            cache des réponses (utilisé par essai_llm et les agents)
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Protocol

import litellm
import yaml
from litellm import Router
from pydantic import BaseModel

from contracts.plateforme import EntreeAudit, ServiceAudit, UtilisateurCourant

journal = logging.getLogger("bni_ai.llm")
litellm.telemetry = False
# Les modèles récents refusent certains réglages (ex. temperature) : on les ignore au lieu d'échouer.
litellm.drop_params = True

CONFIG_PAR_DEFAUT = Path(__file__).resolve().parents[1] / "config" / "llm.yaml"


def charger_config(chemin: Path = CONFIG_PAR_DEFAUT) -> dict[str, Any]:
    """Lit llm.yaml puis applique les surcharges LLM_MODELE_<ALIAS> du .env."""
    config = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    for alias, params in config["modeles"].items():
        surcharge = os.environ.get(f"LLM_MODELE_{alias.upper()}")
        if surcharge:
            params["model"] = surcharge
    inconnus = {a for a in config["taches"].values() if a not in config["modeles"]}
    inconnus |= {a for cible in config.get("replis", {}).values() for a in cible
                 if a not in config["modeles"]}
    if inconnus:
        raise ValueError(f"alias absents de « modeles » dans llm.yaml : {sorted(inconnus)}")
    return config


class ReponseLLM(BaseModel):
    texte: str
    tache: str
    alias: str
    modele: str
    jetons_entree: int
    jetons_sortie: int
    cout_usd: float
    duree_ms: int
    depuis_cache: bool


class CacheLLM(Protocol):
    def lire(self, cle: str) -> str | None: ...
    def ecrire(self, cle: str, valeur: str) -> None: ...


class CacheRedis:
    """Cache des réponses dans Redis (clé = empreinte du modèle, des messages et des réglages)."""

    def __init__(self, url: str, duree_s: int = 7 * 24 * 3600) -> None:
        import redis

        self._redis = redis.Redis.from_url(url, socket_timeout=2, socket_connect_timeout=2)
        self._duree_s = duree_s

    def lire(self, cle: str) -> str | None:
        try:
            valeur = self._redis.get(cle)
        except Exception as exc:  # noqa: BLE001 - un cache en panne ne doit pas bloquer l'appel
            journal.warning("cache LLM indisponible : %s", exc)
            return None
        return valeur.decode() if valeur is not None else None

    def ecrire(self, cle: str, valeur: str) -> None:
        try:
            self._redis.set(cle, valeur, ex=self._duree_s)
        except Exception as exc:  # noqa: BLE001
            journal.warning("cache LLM indisponible : %s", exc)


class PasserelleLLM:
    def __init__(
        self,
        audit: ServiceAudit,
        *,
        config: dict[str, Any] | None = None,
        cache: CacheLLM | None = None,
        offre: str | None = None,
        tentatives: int = 2,
    ) -> None:
        self._audit = audit
        self._cache = cache
        self._offre = offre or os.environ.get("LLM_OFFRE", "gratuite")
        config = config or charger_config()
        self.taches: dict[str, str] = dict(config["taches"])
        self.modeles: dict[str, str] = {a: p["model"] for a, p in config["modeles"].items()}
        self._router = Router(
            model_list=[
                {"model_name": alias, "litellm_params": dict(params)}
                for alias, params in config["modeles"].items()
            ],
            # Ex. quota gratuit dépassé (erreur 429) sur « avance » : on se replie sur « rapide ».
            fallbacks=[{alias: cibles} for alias, cibles in config.get("replis", {}).items()],
            num_retries=tentatives,
            retry_after=2,
        )

    def generer(
        self,
        tache: str,
        messages: list[dict[str, str]],
        *,
        utilisateur: UtilisateurCourant | None = None,
        **options: Any,
    ) -> ReponseLLM:
        if tache not in self.taches:
            raise ValueError(f"tâche inconnue : {tache!r} (attendu : {sorted(self.taches)})")
        alias = self.taches[tache]
        cle = self._cle_cache(alias, messages, options)
        debut = time.perf_counter()

        en_cache = self._cache.lire(cle) if self._cache else None
        if en_cache is not None:
            donnees = json.loads(en_cache)
            reponse = ReponseLLM(
                **{**donnees, "tache": tache, "cout_usd": 0.0, "depuis_cache": True,
                   "duree_ms": int((time.perf_counter() - debut) * 1000)}
            )
        else:
            brute = self._router.completion(
                model=alias, messages=messages, **options
            )
            usage = getattr(brute, "usage", None)
            reponse = ReponseLLM(
                texte=brute.choices[0].message.content or "",
                tache=tache,
                alias=alias,
                modele=brute.model or self.modeles[alias],
                jetons_entree=getattr(usage, "prompt_tokens", 0) or 0,
                jetons_sortie=getattr(usage, "completion_tokens", 0) or 0,
                cout_usd=self._cout(brute),
                duree_ms=int((time.perf_counter() - debut) * 1000),
                depuis_cache=False,
            )
            if self._cache:
                self._cache.ecrire(cle, reponse.model_dump_json(exclude={"tache", "duree_ms"}))

        self._tracer(reponse, utilisateur)
        return reponse

    # --- interne -----------------------------------------------------------------------------

    def _cle_cache(self, alias: str, messages: list[dict[str, str]], options: dict) -> str:
        reglages = {k: v for k, v in options.items() if k != "mock_response"}
        contenu = json.dumps(
            {"modele": self.modeles[alias], "messages": messages, "reglages": reglages},
            sort_keys=True, ensure_ascii=False, default=str,
        )
        return "bni:llm:" + hashlib.sha256(contenu.encode()).hexdigest()

    @staticmethod
    def _cout(brute: Any) -> float:
        try:
            return float(litellm.completion_cost(completion_response=brute))
        except Exception:  # noqa: BLE001 - modèle absent de la table des prix : coût inconnu
            return 0.0

    def _tracer(self, r: ReponseLLM, utilisateur: UtilisateurCourant | None) -> None:
        details = {
            "tache": r.tache, "alias": r.alias, "modele": r.modele,
            "jetons_entree": r.jetons_entree, "jetons_sortie": r.jetons_sortie,
            "cout_usd": round(r.cout_usd, 8), "cout_theorique": self._offre == "gratuite",
            "duree_ms": r.duree_ms, "depuis_cache": r.depuis_cache,
        }
        # Trace structurée (une ligne JSON) puis entrée non modifiable dans le journal d'audit.
        journal.info(json.dumps({"evenement": "llm.appel", **details}, ensure_ascii=False))
        self._audit.enregistrer(EntreeAudit(
            action="llm.appel",
            acteur_id=utilisateur.id if utilisateur else None,
            acteur_role=utilisateur.role if utilisateur else None,
            objet_type="llm",
            objet_id=r.tache,
            details=details,
        ))