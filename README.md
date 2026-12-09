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
  ingestion/  retrieval/  graph/  agents/  contracts/  tests/
frontend/         interface React (Vite + TypeScript + Tailwind)
db/init/          extensions PostgreSQL créées à l'initialisation du volume
db/migrations/    migrations Alembic du schéma
data/             fichiers locaux, ignoré par Git (les originaux vont dans le stockage objet)
eval/             jeu de test et scripts de mesure
docs/             cahier des charges, contrats d'interface, système de design, décisions, rapports
scripts/          scripts utilitaires (classement du corpus…)
```

## Prérequis

- **Docker Desktop** avec WSL 2, lancé avant toute commande `docker compose`
  (icône de la baleine : « Engine running »).
- **Python 3.12** et un environnement virtuel.
- **Node.js 20** et npm (l'interface tourne hors Docker).
- **Environ 2 Go de RAM libres pour la pile** (voir « Mémoire » plus bas).

> **Important (Windows) : ne pas cloner le dépôt dans un dossier OneDrive.** La synchronisation verrouille
> les dossiers : `git checkout` échoue (« Deletion of directory … failed ») et Docker devient lent.
> Cloner par exemple dans `C:\dev\` ou sur un Bureau non synchronisé.

## Démarrage

Commandes pour l'invite de commandes Windows (`cmd`), à lancer à la racine du dépôt.

**1. Configuration**

```cmd
copy .env.example .env
notepad .env
```

Remplacer les trois mots de passe `changez_moi_...` (au moins 8 caractères, sans espace ni `#`) et le secret
`JWT_SECRET` (au moins 32 caractères). Un `.env` déjà créé doit recevoir la ligne `JWT_SECRET` de
`.env.example`.

**2. Lancer la pile**

```cmd
docker compose up -d --build
docker compose ps
```

Services lancés : PostgreSQL + pgvector, Neo4j, OpenSearch, Redis, stockage objet S3 et l'API.
Le premier démarrage prend plus de 10 minutes (téléchargement d'environ 3 Go d'images). Attendre que
`postgres`, `neo4j`, `opensearch` et `redis` soient `(healthy)`.

**3. Appliquer les migrations** (à faire sur chaque machine : chacune a sa propre base)

```cmd
pip install alembic sqlalchemy "psycopg[binary]" python-dotenv
cd backend
alembic upgrade head
cd ..
```

Vérification : (`documents`, `passages`, `relations`, `documents_en_attente`, `journal_audit`, `utilisateurs`…).
Si `alembic` n'est « pas reconnu » (Python du Microsoft Store), utiliser `python -m alembic upgrade head`.

**4. Vérifier l'état des services**

Ouvrir http://localhost:8000/health/services : `"status": "ok"` et les cinq services (postgres, neo4j,
minio, redis, opensearch) à `ok`.

**5. Interface**

```cmd
cd frontend
npm install
npm run dev
```

| Service | Adresse |
|---|---|
| Interface | http://localhost:5173 |
| API (documentation) | http://localhost:8000/docs |
| État des services | http://localhost:8000/health/services |
| Neo4j | http://localhost:7474 |
| OpenSearch | http://localhost:9200 |
| Console du stockage objet (pgsty/silo, API S3) | http://localhost:9001 |
| Redis | `localhost:6379` |
| Mailpit (boîte de réception des e-mails, optionnel) | http://localhost:8025 |

Mailpit ne démarre qu'avec le profil `mail` (`docker compose --profile mail up -d`, après avoir mis
`SMTP_HOST=mailpit` dans `.env`). Sans lui, les e-mails (activation ou refus d'un compte expert) sont
seulement écrits dans les logs de l'API.

Le backend embarque `ai-service/contracts` et `ai-service/plateforme` (contextes de build nommés dans
`docker-compose.yml`) : après une modification de ces dossiers, relancer `docker compose up -d --build`.

Commandes utiles : `docker compose down` (arrêt, données conservées), `docker compose logs -f backend`,
`docker stats --no-stream` (mémoire par conteneur). `docker compose down -v` **supprime toutes les
données**.

## Mémoire

Mesure de la pile complète au repos (base vide), le 8 décembre 2026 :

| Service | RAM |
|---|---|
| OpenSearch (heap 512 Mo) | 0,90 Go |
| Neo4j (heap 512 Mo + page cache 256 Mo) | 0,82 Go |
| API | 0,11 Go |
| Stockage objet | 0,07 Go |
| PostgreSQL | 0,04 Go |
| Redis | < 0,01 Go |
| **Total** | **≈ 1,9 Go** |

À remesurer en phase 3 avec BGE-M3 et le reranker (environ 3 Go de plus).

## Dépannage

| Symptôme | Cause et solution |
|---|---|
| `ports are not available … 5432` | Un PostgreSQL est installé sous Windows. Trouver le service (`sc query type= service state= all \| findstr /i postgres`), puis, en administrateur : `net stop postgresql-x64-XX` et `sc config postgresql-x64-XX start= demand`. |
| Autre port déjà pris (7474, 9200…) | `netstat -ano \| findstr :<port>` donne le PID du programme ; `tasklist /fi "pid eq <PID>"` donne son nom. |
| `Deletion of directory … failed` pendant `git checkout` | Dépôt dans OneDrive : le recloner hors de OneDrive (voir Prérequis). |
| `docker compose config -q` : `mapping key … already defined` | Erreur d'indentation dans `docker-compose.yml` : espaces uniquement, jamais de tabulation. |
| Neo4j reste `starting` | Normal au premier lancement (jusqu'à 5 minutes). Sinon : `docker compose logs neo4j`. |
| `/health/services` renvoie `degraded` | Le message `ERREUR : …` indique le service en cause ; vérifier `docker compose ps`. |
| `docker compose up --build` : `failed to resolve source metadata … lookup http.docker.internal … i/o timeout` | Le DNS interne de Docker Desktop ne répond pas. Quitter Docker Desktop, lancer `wsl --shutdown`, rouvrir Docker Desktop, puis tester `docker pull python:3.12-slim`. Sinon couper le VPN ou changer de réseau. |
| `alembic` : `Le terme « alembic » n'est pas reconnu` | Le dossier des scripts Python n'est pas dans le PATH (Python du Microsoft Store) : utiliser `python -m alembic upgrade head`. |
| `JWT_SECRET` vide (avertissement de `docker compose`) | `.env` créé avant la carte 1.2 : y ajouter la ligne `JWT_SECRET` de `.env.example`. |

## Tests

```cmd
pip install -r backend\requirements-dev.txt -r ai-service\requirements-dev.txt
cd backend
ruff check .
python -m pytest
cd ..\ai-service
ruff check .
python -m pytest
cd ..
```
Les tests des comptes (backend) et du journal d'audit (ai-service) ont besoin d'une base PostgreSQL migrée
(`alembic upgrade head`, pile Docker lancée) : sans base joignable ils sont ignorés sur un poste de
travail. Dans la CI, une base jetable est fournie et ces tests sont obligatoires.

La CI GitHub Actions lance les mêmes vérifications à chaque push et pull request, plus
`docker compose config -q`.

## Branches et pull requests

- `main` : toujours fonctionnelle, modifiée uniquement par pull request relue, CI verte.
- Une branche par carte Trello, créée depuis `main` à jour : `p1-1-...`, `feat/...`.
- Chaque pull request est relue par l'autre membre du binôme, puis fusionnée en « Squash and merge ».
- Les fichiers communs (`docs/contrats*.md`, `ai-service/contracts/`, migrations, `docker-compose.yml`)
  sont relus par les deux.

Ne jamais committer `.env`, une clé d'API ni un document (les PDF sont ignorés par Git).