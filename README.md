# BNI-AI · Bibliothèque Normative Intelligente d'Amen Invest

## Objectif

Plateforme interne de gestion des connaissances réglementaires, juridiques et fiscales pour Amen Invest
(intermédiaire en Bourse, Tunisie). Elle répond en français et en arabe, cite chaque source au niveau du
passage, calcule un score de fiabilité et renvoie vers un expert quand la confiance est insuffisante.

Ce n'est pas un simple chatbot : c'est un référentiel versionné et traçable. Aucun texte n'est indexé sans
validation du comité des risques, et aucun chiffre fiscal n'est produit par le modèle de langage.

Référence : `docs/BNI-AI_Cahier_des_charges.docx`. Règles de travail détaillées : `CLAUDE.md`.

## Arborescence

```
backend/          API FastAPI (auth, documents, questions)
  app/api/        routes
  app/models/     modèles SQLAlchemy
  app/schemas/    schémas Pydantic
  tests/
ai-service/       ingestion, embeddings, recherche hybride, graphe Neo4j, agents LangGraph
  ingestion/  retrieval/  graph/  agents/  tests/
frontend/         interface React (Vite + TypeScript + Tailwind)
db/init/          extensions PostgreSQL créées à l'initialisation du volume
db/migrations/    migrations Alembic du schéma
data/             fichiers locaux, ignoré par Git (les originaux vont dans le stockage objet)
eval/             jeu de test et scripts de mesure
docs/             cahier des charges, système de design, décisions, rapports
```

## Prérequis

- Docker Desktop (lancé avant toute commande `docker compose`)
- Python 3.12
- Node.js 20 et npm (l'interface tourne hors Docker)

## Démarrage

```powershell
Copy-Item .env.example .env      # puis changer les mots de passe dans .env
docker compose up -d --build     # PostgreSQL + pgvector, Neo4j, stockage objet S3, API
cd frontend; npm install; npm run dev
```

Le premier démarrage prend plus de 10 minutes (téléchargement des images ; Neo4j met environ 5 minutes à
devenir sain).

| Service | Adresse |
|---|---|
| Interface | http://localhost:5173 |
| API (documentation) | http://localhost:8000/docs |
| État des services | http://localhost:8000/health/services |
| Neo4j | http://localhost:7474 |
| Console du stockage objet (pgsty/silo, API S3) | http://localhost:9001 |

## Tests

```powershell
cd backend; python -m pytest; ruff check .
cd ai-service; python -m pytest; ruff check .
```

## Branches

- `main` : protégée, toujours fonctionnelle, modifiée uniquement par pull request relue.
- `dev` : intégration.
- `feature/<carte-trello>` : une branche par carte, par exemple `feature/P1-1-stockage-objet`.

Ne jamais committer `.env`, une clé d'API ni un document (les PDF sont ignorés par Git).
