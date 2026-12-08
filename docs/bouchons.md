# Bouchons à remplacer

Un **bouchon** (stub) est une version simplifiée d'un service, en mémoire, qui respecte exactement le
même contrat (`Protocol`) que le vrai service. Il permet à chaque piste d'avancer et de tester son code
sans attendre la brique de l'autre.

Tous les bouchons vivent dans `ai-service/contracts/` et respectent un contrat figé. Le jour où la vraie
brique est livrée, on remplace le bouchon **à l'endroit où il est injecté** : le code appelant ne change
pas.

## Règles

1. La vraie implémentation respecte **le même Protocol** que le bouchon (mêmes méthodes, mêmes types).
2. Elle passe **les mêmes tests de contrat** que le bouchon, plus ses tests propres (base, réseau…).
3. Le code appelant reçoit le service en paramètre (injection) au lieu de créer le bouchon lui-même.
4. Une fois le vrai service livré, le bouchon reste disponible **pour les tests uniquement**.

## Liste

| # | Bouchon | Fichier | Remplacé par | Carte | Responsable | État |
|---|---|---|---|---|---|---|
| 1 | `utilisateur_factice()` | `contracts/stubs.py` | Authentification réelle (jeton) | 1.2 | Chayma | À faire |
| 2 | `AuditEnMemoire` | `contracts/stubs.py` | `plateforme.audit.AuditPostgres` (table `journal_audit`, ajout seul) | 1.3 | Yassmine | Fait |
| 3 | `WorkflowEnMemoire` | `contracts/stubs.py` | Workflow de validation réel (table `demandes_validation`) | 4.2 | Chayma | À faire |
| 4 | `RechercheEnMemoire` | `contracts/recherche.py` | Recherche hybride (pgvector, OpenSearch, graphe) | 3.1, 3.3 | Chayma | À faire |
| 5 | `GrapheEnMemoire` | `contracts/graphe.py` | Requêtes Cypher sur Neo4j | 2.3 | Yassmine | À faire |
| 6 | `EnAttenteEnMemoire`, `exemple_texte_modificatif()` | `contracts/en_attente.py` | Ingestion contrôlée et veille (table `documents_en_attente`) ; lus par 6.2 et 7.2 | 4.1, 6.1 | Yassmine | À faire |

Les données de `exemple_texte_modificatif()` sont fictives (titre « [Exemple] »).
Tout bouchon écrit plus tard sur place (par exemple pour la recherche avant 3.3) est à ajouter ici.

## Repérage

```
grep -rn "EnMemoire\|factice\|exemple_" ai-service/ backend/
```

**Critère de fin du projet** : plus aucun import de ces noms en dehors des tests.
