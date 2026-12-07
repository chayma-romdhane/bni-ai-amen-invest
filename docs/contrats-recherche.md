# Contrat : interface de recherche (carte 1.0)

À fusionner dans `docs/contrats.md` (section « Recherche »). Types : `ai-service/contracts/recherche.py`.
Appelée par les agents (piste Chayma), implémentée par la recherche hybride (piste Yassmine, étape 3).
À ne pas confondre avec `POST /api/v1/recherche` (contrat d'API, avec mode et filtres) : cette interface
est interne, entre agents et moteur de recherche.

## Signature

```python
search(question, langue=None, date=None, k=10, *, type_corpus=None, inclure_abroges=False)
    -> list[PassageTrouve]
```

| Paramètre | Sens |
|---|---|
| `question` | 2 à 500 caractères (mêmes bornes que l'API) |
| `langue` | Langue de la question (`fr` ou `ar`) pour l'analyse lexicale. **Ce n'est pas un filtre** : une question en français peut renvoyer un passage arabe (l'arabe fait foi, CLAUDE.md règle 3) |
| `date` | Date d'application visée ; `None` = aujourd'hui (UTC) |
| `k` | 1 à 50 |
| `type_corpus` | Agent juridique : `["juridique", "fiscal et juridique"]` ; agent fiscal : `["fiscal", "fiscal et juridique"]` ; `None` = tout |
| `inclure_abroges` | `False` par défaut : les passages au statut `abroge` sont écartés |

Écarts avec la ligne de la carte (`search(question, langue, date, k)`) : deux paramètres facultatifs
ajoutés (`type_corpus`, `inclure_abroges`), repris des filtres déjà présents dans le contrat d'API.

## Résultat : `PassageTrouve`

`id` (`D0001-P0012`), `document_id`, `texte`, `reference` (ex. « Décret n° 2009-349 du 09/02/2009,
art. 12 »), `article`, `version`, `statut` (`en_vigueur`, `modifie`, `abroge`, `inconnu`),
`date_debut_effet`, `date_fin_effet`, `langue` (`fr`, `ar`, `fr/ar`), `type_corpus`, `score`.
La carte listait « date d'effet » : on expose les deux bornes de la migration 008, plus `document_id`
et `type_corpus` pour citer et filtrer sans second appel.

## Règles

1. **Au plus `k` résultats, du plus au moins pertinent.** `score` est compris entre 0 et 1 (le moteur
   normalise ; il alimente la composante « qualité de la récupération » du score de fiabilité, 20 %).
2. **Applicabilité** (`est_applicable`) : un passage est renvoyé si
   `date_debut_effet <= date` (ou début inconnu) et `date_fin_effet > date` (ou fin inconnue).
   Début inclus, fin exclue.
3. **Seuls les documents `publie`** sont cherchés (contrats.md §1).
4. **Liste vide = « aucune source »** : le vérificateur en déduit la catégorie 3. Ce n'est pas une
   erreur.
5. **Panne** : `RechercheIndisponible`. L'appelant signale une panne ; il ne conclut pas à l'absence
   de texte.
6. `id` d'un passage commence toujours par l'`id` de son document.

## À confirmer avec Yassmine

- **Borne inconnue.** Écrite telle quelle, la condition SQL de la migration 008
  (`date_debut_effet <= d`) écarte les passages dont `date_debut_effet` est nul. Le contrat dit
  l'inverse (borne inconnue = applicable) pour ne pas perdre un texte à cause d'une date manquante.
  L'implémentation doit donc écrire `date_debut_effet IS NULL OR date_debut_effet <= d`.
- **`langue` n'est pas un filtre.** Si elle préfère filtrer, il faut un paramètre distinct.
- **Normalisation du score** entre 0 et 1 (le score brut d'une fusion RRF n'est pas borné).
- **Bouchon sur le corpus pilote** (21 documents) : à elle ; `RechercheEnMemoire` n'en est que la
  version minimale pour tester les règles ci-dessus.
