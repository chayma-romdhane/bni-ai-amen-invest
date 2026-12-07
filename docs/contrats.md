# Contrats d'interface BNI-AI (MVP)

Ce document fige les interfaces entre les deux pistes de travail. Chacune développe derrière
ces interfaces et utilise un stub tant que la brique de l'autre n'est pas livrée.
Toute modification de ce fichier ou de `ai-service/contracts/` se fait à deux (PR relue par les deux).

## 1. Schéma de données (source de vérité)

- Les migrations `db/migrations/versions/001` à `008` définissent le schéma. Aucune table
  n'est créée ou modifiée en dehors d'une migration.
- Le contrat d'API (`backend/app/schemas/`) reprend les mêmes noms de champs et les mêmes valeurs.
- Tables principales :
  - `documents` : un texte (id `D0001`), avec `type`, `domaine`, `type_corpus`, `langue`,
    `statut_juridique` (en_vigueur, modifie, abroge, inconnu), `statut_publication`
    (en_attente, publie), `sha256`, `chemin_fichier`.
  - `passages` : un découpage du texte (id `D0001-P0012`), avec `article`, `hierarchie`,
    `page`, `langue`, `texte`, et (migration 008) `version`, `date_debut_effet`,
    `date_fin_effet`, `statut_juridique`, `synchronise_le`.
  - `relations` : les 9 relations entre textes (modifie, abroge, remplace, applique,
    renvoie_a, exception_de, cite, concerne, traduction_de).
- `type_corpus` (migration 007) : juridique | fiscal | fiscal et juridique.
  Rempli à partir de `data/inventaire_corpus.csv` (script `scripts/classer_corpus.py`).
  - agent juridique : `type_corpus IN ('juridique', 'fiscal et juridique')`
  - agent fiscal : `type_corpus IN ('fiscal', 'fiscal et juridique')`
- Seuls les documents `statut_publication = publie` sont indexés et visibles des agents.

### Décision : version et date d'effet des passages

- **Source de vérité : le graphe Neo4j.** Il calcule statut, version et période d'effet de chaque
  article à partir des relations modifie, abroge et remplace.
- **Copie dans PostgreSQL** (migration 008, table `passages`) : `version`, `date_debut_effet`,
  `date_fin_effet`, `statut_juridique`, `synchronise_le`. Mise à jour par la synchronisation
  du graphe (carte 2.3) après chaque chargement et chaque validation du comité.
- **La recherche lit uniquement la copie** : un passage est applicable à la date d si
  `date_debut_effet <= d` et (`date_fin_effet` vide ou `> d`). Elle n'interroge pas Neo4j
  pendant le filtrage ; elle l'utilise seulement pour l'expansion (textes liés).
- **En attendant le graphe** : `statut_juridique` est recopié depuis `documents`, `version = 1`,
  `date_debut_effet = date_texte` du document, `date_fin_effet` vide.

### État

- Migrations 007 et 008 écrites, **non encore testées** (`alembic upgrade head` à lancer
  quand la pile Docker sera disponible).
