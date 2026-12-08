# Contrats : requêtes du graphe et document « en attente »

Complète `docs/contrats.md` (carte 1.0). Deux interfaces entre la piste Connaissance (Yassmine) et la piste Plateforme et IA :

| Interface | Produit par | Lu par | Code |
|---|---|---|---|
| Requêtes du graphe (`ServiceGraphe`) | Connaissance (Neo4j) | agents juridique, fiscal, veille et impact, vérificateur | `ai-service/contracts/graphe.py` |
| Document « en attente » (`DocumentEnAttente`) | Connaissance (ingestion, veille) | page de validation du comité, agent veille et impact (6.2, 7.2) | `ai-service/contracts/en_attente.py` |

Statut : décisions de la section 3 discutées entre Yosri et Yassmine ; la PR est relue par Yassmine, qui connaît le modèle Neo4j.

> **Règle centrale : rien n'entre dans la base avant la validation du comité des risques.**
> Un document en attente n'est ni indexé, ni visible des agents, ni écrit dans le graphe. Ses
> statuts et relations ne sont que des propositions. Seule la décision du comité (validation) déclenche
> leur application ; un refus ne laisse aucune trace dans le graphe (le refus est tracé dans le journal d'audit).

## 1. Requêtes du graphe

Cinq requêtes prédéfinies, pas de text-to-Cypher (CLAUDE.md). Les agents appellent des méthodes Python ; le Cypher reste dans l'implémentation. Un bouchon, `GrapheEnMemoire`, sert de référence et de test.

| Méthode | Question posée | Retour |
|---|---|---|
| `statut_article(document_id, article, a_la_date=None)` | Cet article est-il en vigueur à cette date ? | `StatutArticle` |
| `versions(document_id, article)` | Quelles sont ses versions successives ? | `list[VersionArticle]`, de la plus ancienne à la plus récente |
| `textes_lies(document_id, types=None, profondeur=1, seulement_validees=True)` | Quels textes lui sont reliés ? | `list[TexteLie]` |
| `textes_modificateurs(document_id, article=None)` | Quels textes le modifient, l'abrogent ou le remplacent ? | `list[TexteModificateur]`, par date d'effet croissante |
| `traduction(document_id)` | Où est la version dans l'autre langue ? | `TraductionTexte` ou `None` |

Règles :

- **Dates** : même règle que la recherche, début inclus, fin exclue, bornes vides = ouvertes. `a_la_date=None` veut dire aujourd'hui.
- **Inconnu n'est pas une erreur** : article ou texte absent du graphe, ou date antérieure à la première version, donne `statut = "inconnu"` avec `version = None`. Les agents traitent « inconnu » comme une réserve (jamais comme « en vigueur »).
- **Panne** : `GrapheIndisponible` si Neo4j ne répond pas. Une liste vide veut dire « rien trouvé », pas « panne ».
- **Relations** : `seulement_validees=True` par défaut. Seules les relations validées par le comité comptent ; les propositions non validées ne sont visibles qu'en passant `False` (écran du comité).
- **Textes liés** : dans les deux sens, sans doublon, le texte de départ exclu, `profondeur` de 1 à 3, triés par profondeur, type puis identifiant. Seuls les documents publiés sont renvoyés (CLAUDE.md : aucun texte n'est visible avant validation).
- **Source de vérité** : ces méthodes lisent Neo4j. Le filtrage par date de la recherche continue de lire la copie PostgreSQL (migration 008, `docs/contrats.md` §1).

## 2. Document « en attente »

Suit le CDC §5.5 : empreinte et doublons, référence, classement, articles touchés avec comparaison, résumé, jusqu'à validation.

`DocumentEnAttente` contient :

- `document_id`, `origine` (`depot` ou `veille`), `detecte_le`, `etat` (`detecte`, `en_analyse`, `pret_pour_validation`, `echec`), `sha256`, `source_url`
- `reference` : titre, type, numéro, date, autorité, domaine, langue (valeurs des référentiels de l'API)
- `doublon` : texte doublon, exact ou non, similarité
- `classement` (vide tant que l'analyse n'est pas terminée, obligatoire à l'état `pret_pour_validation`) : `nouveau_texte`, `nouvelle_version`, `texte_modificatif`, `texte_abrogatif`, avec `texte_rattache_id` et `date_effet`
- `articles_touches` : par article, `changement`, `ancien_texte`, `nouveau_texte`, `diff`, `statut_propose` (le nouveau statut à écrire dans le graphe), `date_effet`, `confiance`
- `relations_proposees` : les relations que la validation ajoutera au graphe (la `portee` ne concerne que `abroge`, comme la table `relations`)
- `resume` : résumé des changements présenté au comité ; `erreur` si l'ingestion a échoué

Cohérences vérifiées par le modèle : un classement autre que `nouveau_texte` exige `texte_rattache_id` ; un `texte_modificatif` liste ses articles touchés ; un `echec` précise l'erreur ; un document n'est pas son propre doublon.

La piste Plateforme lit via `ServiceDocumentsEnAttente` (`lister`, `lire`), en lecture seule. **Valider ou refuser passe par le workflow** (`ServiceWorkflow`, `docs/contrats-plateforme.md` §4), et la décision appartient au comité des risques seul (circuit document : état `en_attente_comite`, sans expert).

Séquence :
1. L'ingestion produit le `DocumentEnAttente` (`statut_publication = en_attente`). Rien n'est modifié dans le graphe ni dans l'index.
2. Le comité lit le document, le diff et le résumé, puis valide ou refuse.
3. **Validation** : la piste Connaissance applique alors les `statut_propose` et les `relations_proposees` dans le graphe, publie le document, l'indexe et resynchronise PostgreSQL (carte 2.3). Les relations deviennent « validées ».
4. **Refus** : le document reste hors base ; la décision et le motif sont enregistrés dans le journal d'audit.

`exemple_texte_modificatif()` fournit un cas complet (fictif) pour développer l'agent veille et impact sans attendre la vraie veille.

## 2 bis. Stockage : décision

**Décidé : table PostgreSQL `documents_en_attente`**, avec une colonne JSONB pour le détail. La migration est écrite par Yosri ; l'ingestion de Yassmine écrit dans la table.

- Colonnes simples, pour lister et filtrer : `document_id` (clé étrangère vers `documents`), `origine`, `etat`, `classement`, `texte_rattache_id`, `date_effet`, `detecte_le`, `resume`, `erreur`.
- Colonnes JSONB, lues en bloc par le comité : `reference`, `articles_touches`, `relations_proposees`, `doublon`. Le `sha256` reste dans `documents`.
- Pas dans Neo4j : aucune information n'entre dans le graphe avant la validation du comité.
- Pas de fichier JSON dans le stockage objet : on ne pourrait ni filtrer ni lier à la transaction.
- **La fiche est conservée après la décision** : elle prouve ce que le comité avait sous les yeux. La décision (qui, quand, motif) reste dans `demandes_validation` et dans le journal d'audit.
- **Migration** : numérotée par Yosri à la suite de la 008, dans le même ordre que les tables de la plateforme (`docs/contrats-plateforme.md` §2), pour éviter deux fichiers au même numéro.

## 3. Décisions

Choix discutés et validés entre Yosri et Yassmine. **Mis en œuvre par la migration `009_graphe_et_documents_en_attente`** (testée sur PostgreSQL 16 : montée, descente, remontée). **Yosri écrit les migrations et les changements de schéma correspondants** (`relations.date_effet`, `passages.article_cle`, valeur `refuse`, table `documents_en_attente`) ; Yassmine les relit dans la PR et alimente ensuite ces champs depuis l'extraction et l'ingestion.

1. **Libellés d'articles : clé normalisée.** Le libellé reste pour l'affichage (« Article 12 »). Le graphe, le diff et la recherche comparent une clé : « Article 12 » et « الفصل 12 » donnent `12` ; « 12 bis » et « 12 مكرر » donnent `12-bis` ; idem `ter`, `quater`. Même clé en français et en arabe, pour que la relation de traduction rapproche les articles. Fonctions de référence : `cle_article` et `cles_articles` dans `contracts/graphe.py`. Limite : les intervalles (« 12 à 14 ») ne sont pas développés. Colonne à prévoir : `passages.article_cle`.
2. **Date d'effet d'une relation : colonne `date_effet` (DATE, optionnelle) sur `relations`**, copiée sur l'arête Neo4j à la synchronisation (carte 2.3). Repli si inconnue : date du texte modificatif ; sinon vide (version sans borne).
3. **Diff** : diff unifié par article (`difflib`) avec l'ancien et le nouveau texte complets ; le champ `diff` reste optionnel, il se recalcule. Le frontend fait sa propre mise en évidence. Granularité article suffisante pour le MVP (CDC §5.5).
4. **Relations proposées** : reprennent les champs de la table `relations` : `portee`, `articles`, `confiance`, `extrait`. Le comité voit la phrase sur laquelle repose chaque relation.
5. **`document_id` attribué dès la détection** : la ligne existe dans `documents` avec `statut_publication = en_attente`, et la fiche s'y rattache. **Ajouter la valeur `refuse` à `statut_publication`** (migration) : sans elle, un document refusé reste « en attente » et réapparaît dans la liste du comité. Le frontend et le workflow (`refusee`) ont déjà cet état. Les identifiants des documents refusés ne sont jamais réutilisés.

## 4. Ce que cela change pour la piste Plateforme

- Les agents de la piste Plateforme s'écrivent contre `ServiceGraphe` avec `GrapheEnMemoire`, sans attendre Neo4j.
- La page de validation du comité (6.2) et l'agent veille et impact (7.2) s'écrivent contre `ServiceDocumentsEnAttente` avec `EnAttenteEnMemoire`.
- Les champs du frontend `RegulatoryNovelty` (`changes`, `articles`, `impact`, `previousVersionId`) se déduisent de ce format ; le champ `impact` est produit par l'agent veille et impact, pas par l'ingestion.
