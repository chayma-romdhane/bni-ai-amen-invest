# BNI-AI · Bibliothèque Normative Intelligente d'Amen Invest

Plateforme interne de gestion des connaissances réglementaires, juridiques et fiscales pour Amen Invest
(intermédiaire en Bourse, Tunisie). Elle répond en français et en arabe, cite chaque source au niveau du
passage, calcule un score de fiabilité et renvoie vers un expert quand la confiance est insuffisante.
Ce n'est pas un simple chatbot : c'est un référentiel vivant, versionné et traçable.

Document de référence : `docs/BNI-AI_Cahier_des_charges.docx`. Les numéros de section (§) renvoient à ce document.

## Structure du dépôt

```
frontend/   Interface React (Vite + TypeScript + Tailwind). Données factices : src/data/seed.ts
backend/    API FastAPI (Python 3.12) : app/ (main, config, health, storage, api/, models/, schemas/), tests/
ai-service/ ingestion/ (dont inventaire_cmf.py), retrieval/, graph/, agents/, tests/. Pas encore dans le compose
db/init/    Scripts SQL exécutés à la création du volume PostgreSQL
db/migrations/  Migrations Alembic (à venir avec P0-1)
eval/       Jeu de test et scripts de mesure
docs/       Documentation. docs/demos/ = anciennes démos (NE PAS MODIFIER) ; docs/systeme-de-design.md
docker-compose.yml   PostgreSQL+pgvector, Neo4j, stockage objet S3, API. Le frontend tourne HORS Docker.
```

## Stack

| Brique | Choix | Remarque |
|---|---|---|
| Interface | React + Vite + TypeScript + Tailwind | Remplace Streamlit (prévu au cahier des charges) |
| API | FastAPI + Pydantic | Les validations côté serveur sont en Python |
| Base relationnelle + vecteurs | PostgreSQL 16 + pgvector | Extensions `vector` et `pg_trgm` créées par db/init |
| Graphe normatif | Neo4j 5 Community | Alimenté dès l'ingestion (phase 1) |
| Stockage des originaux | `pgsty/silo` (fork de MinIO), API S3 | Voir « Décisions » ; bucket `documents` avec versionnement |
| À venir | LangGraph, LiteLLM, BGE-M3 + reranker, BM25, Prefect, Scrapy | Ajoutés phase par phase, pas avant |

## Commandes (Windows PowerShell, depuis la racine)

```
docker compose up -d --build     # démarre PostgreSQL, Neo4j, stockage, API (Docker Desktop doit tourner)
docker compose ps                # état des services
docker compose logs -f backend   # logs de l'API
cd frontend; npm run dev         # interface sur http://localhost:5173
cd backend; python -m pytest     # tests ; ruff check . pour le style
cd ai-service; python -m pytest  # idem pour ai-service
```

URL : API http://localhost:8000/docs · état http://localhost:8000/health/services ·
Neo4j http://localhost:7474 · console du stockage http://localhost:9001

Au premier démarrage, compter plus de 10 minutes (téléchargement des images, Neo4j met environ 5 minutes
à devenir sain). Les ports sont liés à 127.0.0.1. Les mots de passe viennent de `.env` (copie de `.env.example`).

## Règles non négociables

1. **Aucun chiffre fiscal produit par le LLM.** Impôts, bases et gains viennent uniquement des moteurs de calcul
   d'Amen Invest (§8.4). Le LLM rédige, il ne calcule jamais.
2. **Chaque affirmation est sourcée au niveau du passage.** Sans source, le système répond « aucune source »
   et n'invente rien (§2.3).
3. **Le texte arabe fait foi** (JORT). Citer l'original arabe, même si la question est en français ; la version
   française est « indicative » (§5.7).
4. **Aucun texte n'est indexé sans validation du comité des risques.** Un document importé reste « en attente ».
5. **On ne supprime jamais un texte : on le versionne** (en vigueur, modifié, abrogé, avec dates d'effet).
6. **Journal d'audit non modifiable** : jamais d'UPDATE ni de DELETE sur la table d'audit.
7. **Secrets** : ne jamais committer `.env`, ne jamais écrire une clé ou un mot de passe dans le code ou ce fichier.
8. **Données internes ou clients** : ne pas les envoyer à une API externe sans accord explicite d'Amen Invest.
   Pendant le pilote, seuls des textes publics passent au LLM.
9. Sources officielles uniquement (JORT, legislation.tn, CMF, BVMT, DGELF, CTAF, BCT) ; respecter robots.txt.
   Les miroirs non officiels ne sont jamais cités comme sources fiables.

## Architecture (résumé)

- **Récupération hybride** : pgvector (sens) + BM25 (références exactes) → fusion RRF → filtre statut/date
  (le statut vient du graphe) → reranker → expansion par le graphe. Le graphe relie les textes (MODIFIE, ABROGE,
  REMPLACE, APPLIQUE, RENVOIE_A, EXCEPTION_DE, TRADUCTION_DE, CITE, CONCERNE) (§8.3.4).
- **Agents (LangGraph)** : orchestrateur (routeur) · juridique (inclut le réglementaire : CMF, BVMT, LAB/FT) ·
  fiscal · retour d'expérience · veille et impact · vérificateur · recommandation · rapport · lettre patrimoniale (§8.3).
- **Score de fiabilité (0 à 1)** : fidélité 35 % · récupération 20 % · statut des sources 15 % · concordance 15 %
  · précédent validé 15 %. Catégories : 1 confirmée (≥ 0,80), 2 à valider, 3 à soumettre à l'expert.
  Règles bloquantes : texte abrogé cité → catégorie 2 minimum ; aucune source → catégorie 3 ; sujet sensible →
  catégorie 2 minimum (§5.3).
- **Profils** : collaborateur · expert (compte validé par le comité) · comité des risques (administrateur).

## Décisions prises (ne pas les remettre en cause sans en parler)

- Interface en React/Vite (déjà construite), pas Streamlit.
- Le graphe n'est pas un ajout tardif : nœuds et relations sont créés pendant l'ingestion, et le statut d'un texte
  (en vigueur, modifié, abrogé) est calculé à partir du graphe.
- Requêtes Cypher prédéfinies au départ (pas de text-to-Cypher).
- BM25 : d'abord PostgreSQL ; OpenSearch seulement si l'arabe l'exige.
- Corpus pilote : un volet juridique ET un volet fiscal, avec le jeu de test écrit avec les conseillers.
- Stockage objet : `minio/minio` et `minio/mc` ont disparu de Docker Hub (septembre 2026) et le projet MinIO est
  archivé (plus de correctifs de sécurité). On utilise le fork `pgsty/silo`, accédé uniquement par le protocole S3
  (SDK Python `minio`), pour pouvoir changer de produit plus tard (par exemple RustFS) par simple configuration.
  Le bucket `documents` est créé au démarrage de l'API (`backend/app/storage.py`) avec le versionnement activé.

## Pièges connus (déjà rencontrés)

- **Neo4j** : le service ne doit recevoir aucune variable `NEO4J_*` autre que `NEO4J_AUTH`, sinon il refuse de démarrer.
- **Ne pas réintroduire** `minio/minio`, `minio/mc` ni `quay.io/minio/*` dans le compose.
- **`.gitignore`** : `/data/` n'est ignoré qu'à la racine (sinon `frontend/src/data/seed.ts` disparaît) ; `*.mp4` ignorés.
- **npm** : ne jamais lancer `npm audit fix --force`. L'alerte sur `zod` se traite sur une branche dédiée.
- **ruff** : les `except Exception` volontaires portent `# noqa: BLE001`.
- **Tests** : ne pas utiliser `with TestClient(app)` pour un test qui ne doit pas déclencher le démarrage de l'API
  (il tenterait de joindre le stockage).
- **Docker Desktop** doit être lancé avant toute commande `docker compose`.

## Feuille de route

P0 fondations · P1 corpus, ingestion et graphe de base · P2 recherche hybride, orchestrateur, agent juridique ·
P3 agent fiscal, vérificateur et score · P4 comptes, validation experts, capitalisation · P5 import contrôlé,
veille, mise à jour du graphe · P6 module fiscal client et lettre patrimoniale. Le détail (cartes, critères de fin,
dépendances) est dans Trello. Toute carte porte un critère de fin mesurable.

**État actuel** : P0-3 terminé (stack Docker validée, monorepo, interface dans `frontend/`).
Reste en P0 : contrat d'API déduit de l'interface (P0-2), schéma SQL (P0-1), modèle du graphe (P0-7),
choix du corpus pilote (P0-4), jeu de test (P0-5), demandes à Amen Invest (P0-6).

## Conventions de travail

- Branches : `main` (protégée, PR obligatoire), `dev` (intégration), puis une branche par carte Trello
  (`feature/P1-3-decoupage-articles`). Une pull request relue par l'autre membre du binôme avant fusion.
  `main` reste toujours fonctionnel.
- Commits courts et explicites, en français.
- Python : `ruff check .` doit passer ; chaque module a ses tests. TypeScript en mode strict.
- Chaque changement de découpage, de modèle ou de prompt se mesure sur le jeu de test (jamais « à l'œil »).
- Prompts, paramètres fiscaux et corpus sont versionnés.
- Frontend : respecter `docs/systeme-de-design.md`. Remplacer les données de `seed.ts` par des appels à l'API,
  écran par écran, sans casser la démo qui fonctionne.

## Consignes pour Claude Code

- Répondre en français. Expliquer brièvement ce qui est fait et pourquoi.
- Ne jamais lancer de commande destructive (`git reset --hard`, `rm -rf`, `docker compose down -v`,
  `npm audit fix --force`) sans demander d'abord.
- Ne pas ajouter de dépendance majeure (nouvelle base, nouveau framework) sans en parler. Ne pas modifier `docs/demos/`.
- Avant de modifier un fichier existant, le lire. Après un changement, lancer les tests ou la vérification
  correspondante et dire honnêtement ce qui n'a pas pu être testé.
- Ne pas commiter sans montrer le diff. Ne jamais créer de `.env` avec de vrais mots de passe.
- Si une demande contredit une règle non négociable ci-dessus, le signaler au lieu de l'exécuter.

## Glossaire

CMF Conseil du Marché Financier · BVMT Bourse des Valeurs Mobilières de Tunis · JORT Journal Officiel de la
République Tunisienne · LAB/FT lutte contre le blanchiment et le financement du terrorisme · CTAF Commission
Tunisienne des Analyses Financières · DGELF Direction générale des études et de la législation fiscales ·
CEA Compte Épargne en Actions · IRPP impôt sur le revenu des personnes physiques · PP/PM personne physique /
morale · RAG génération augmentée par la recherche · RRF fusion de classements.
