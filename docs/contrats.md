\# Contrats d'interface BNI-AI (MVP)



Ce document fige les interfaces entre les deux pistes de travail. Chacune développe derrière

ces interfaces et utilise un stub tant que la brique de l'autre n'est pas livrée.

Toute modification de ce fichier ou de `ai-service/contracts/` se fait à deux (PR relue par les deux).



\## 1. Schéma de données (source de vérité)



\- Les migrations `db/migrations/versions/001` à `007` définissent le schéma. Aucune table

&#x20; n'est créée ou modifiée en dehors d'une migration.

\- Le contrat d'API (`backend/app/schemas/`) reprend les mêmes noms de champs et les mêmes valeurs.

\- Tables principales :

&#x20; - `documents` : un texte (id `D0001`), avec `type`, `domaine`, `type\_corpus`, `langue`,

&#x20;   `statut\_juridique` (en\_vigueur, modifie, abroge, inconnu), `statut\_publication`

&#x20;   (en\_attente, publie), `sha256`, `chemin\_fichier`.

&#x20; - `passages` : un découpage du texte (id `D0001-P0012`), avec `article`, `hierarchie`,

&#x20;   `page`, `langue`, `texte`.

&#x20; - `relations` : les 9 relations entre textes (modifie, abroge, remplace, applique,

&#x20;   renvoie\_a, exception\_de, cite, concerne, traduction\_de).

\- `type\_corpus` (migration 007) : juridique | fiscal | fiscal et juridique.

&#x20; Rempli à partir de `data/inventaire\_corpus.csv` (script `scripts/classer\_corpus.py`).

\- Seuls les documents `statut\_publication = publie` sont indexés et visibles des agents.



\### Décision : version et date d'effet des passages

\- \*\*Source de vérité : le graphe Neo4j.\*\* Il calcule statut, version et période d'effet de chaque

&#x20; article à partir des relations modifie, abroge et remplace.

\- \*\*Copie dans PostgreSQL\*\* (migration 008, table `passages`) : `version`, `date\_debut\_effet`,

&#x20; `date\_fin\_effet`, `statut\_juridique`, `synchronise\_le`. Mise à jour par la synchronisation

&#x20; du graphe (carte 2.3) après chaque chargement et chaque validation du comité.

\- \*\*La recherche lit uniquement la copie\*\* : un passage est applicable à la date d si

&#x20; `date\_debut\_effet <= d` et (`date\_fin\_effet` vide ou `> d`). Elle n'interroge pas Neo4j

&#x20; pendant le filtrage ; elle l'utilise seulement pour l'expansion (textes liés).

\- \*\*En attendant le graphe\*\* : `statut\_juridique` est recopié depuis `documents`, `version = 1`,

&#x20; `date\_debut\_effet = date\_texte` du document, `date\_fin\_effet` vide.

