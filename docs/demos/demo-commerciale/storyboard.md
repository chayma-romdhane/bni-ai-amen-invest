# BNI-AI — Storyboard

**Concept :** « De la complexité réglementaire à la décision éclairée ».

**Direction artistique :**
- Fond marine (#012958), avec un dégradé discret et une trame fine qui évoque l'ordre normatif.
- Écrans du prototype dans une fenêtre flottante aux coins arrondis.
- Mises en évidence au vert du logo (#229538), avec une légère pénombre autour de la zone ciblée.
- Signature finale sur fond crème, avec le logo couleur, qui ne s'utilise que sur fond clair.
- Typographies du projet : Source Serif 4 pour les titres, IBM Plex Sans pour l'interface et les sous-titres.

**Transitions :**
- Fondus enchaînés de 0,5 s entre les scènes.
- Fondus de 0,3 s entre deux écrans d'une même scène.
- Coupes franches pendant la frappe au clavier.

**Mouvements de caméra :** recadrages progressifs vers les zones utiles des vraies captures, avec une accélération puis une décélération douces.

**Matière visuelle :** les 36 captures proviennent des maquettes HTML du prototype (`maquettes/`), en 1920 × 1080 à densité ×2. Seules les scènes 2, 3, 13, 14 et 15 sont typographiques ou illustratives.

| # | Scène | Début → fin | Visuel | Mouvement et mise en évidence | Transition de sortie |
|---|---|---|---|---|---|
| 1 | Accroche | 0:00.0 → 0:07.5 | Fond marine, question d'ouverture en Source Serif 78 px | Mots qui apparaissent en suivant la voix, trait vert qui se déploie | Fondu enchaîné |
| 2 | Le constat | 0:06.9 → 0:19.6 | **Illustration** : 12 fiches documentaires (titres fictifs du corpus de démonstration, étiquette « Réf. démo ») dispersées, en profondeur ; à gauche, trois affirmations | Fiches qui dérivent lentement ; affirmations qui apparaissent avec la voix | Fondu enchaîné (les fiches continuent dans la scène 3) |
| 3 | Révélation | 0:19.0 → 0:31.2 | Les fiches se rangent en grille (bibliothèque organisée) puis s'estompent ; logo Amen Invest, « BNI-AI », « Bibliothèque Normative Intelligente » | Rangement progressif, puis apparition de la marque | Fondu vers la première fenêtre produit |
| 4 | Tableau de bord collaborateur | 0:30.6 → 0:41.0 | `collab-tableau-de-bord.html` | Vue entière → salutation et indicateurs → zone « Poser une question » | Fondu |
| 5 | La question | 0:40.4 → 0:48.0 | `collab-assistant.html` : nouvelle conversation, frappe réelle de la question en 12 étapes, envoi, « Analyse du corpus de démonstration… » | Zoom sur la zone de saisie ; curseur vers « Envoyer », clic | Fondu |
| 6 | La réponse | 0:47.4 → 0:57.8 | Réponse obtenue après l'envoi (catégorie 1, fiabilité simulée 92 %, deux références « Réf. démo ») | Catégorie et fiabilité (« simulée ») → réponse synthétique → références citées | Fondu |
| 7 | Escalade vers un expert | 0:57.2 → 1:09.7 | Réponse de catégorie 3 → fenêtre « Demander une validation à un expert » → `collab-expertises.html` | « Sources insuffisantes : catégorie 3 » ; curseur sur « Envoyer la demande » ; suivi étape par étape | Fondu |
| 8 | L'espace expert | 1:09.1 → 1:20.2 | `expert-question.html` (EXP-0140) | Trois zones successives : contexte, recherche documentaire, rédaction | Fondu |
| 9 | Le comité des risques | 1:19.6 → 1:30.3 | `comite-nouveautes.html` → fenêtre « Valider et intégrer » → `comite-base-documentaire.html` | « Changements identifiés » ; clic sur « Valider et intégrer » ; « Base documentaire validée » | Fondu |
| 10 | Conseil — dossier guidé | 1:29.7 → 1:46.0 | `conseil-dossier.html` (CLI-DEMO-001) : étape 1, étape 5 « Calcul de la base imposable », étape 6 « Simulation de l'impôt » | « Dossier client guidé en 7 étapes » → « Base imposable : revenus et déductions » → « Impôt simulé, barème détaillé » | Fondu |
| 11 | Conseil — simulateurs reliés au rapport | 1:45.4 → 1:58.9 | Déclaration annuelle préremplie → simulateur CEA → impôt sur la fortune (CLI-DEMO-004), **clic réel** sur « Intégrer au rapport » → rapport de CLI-DEMO-004 où le résultat apparaît (« Résultat intégré depuis Impôt sur la fortune… ») | « Déclaration annuelle préremplie », « Simulateur CEA », curseur et clic, « Intégré au rapport en un clic », « Résultat repris dans le rapport » | Fondu |
| 12 | Conseil — rapport personnalisé | 1:58.3 → 2:13.9 | `conseil-rapport.html` : page de garde, recommandation d'avantage fiscal, optimisation avant / après, puis rapport CLI-DEMO-003 « Validé par Inès Bouaziz, expert fiscal » | « Recommandation d'avantage fiscal » → « Optimisation : avant / après » → « Validé par un expert fiscal » | Fondu |
| 13 | Centralisation | 2:13.3 → 2:34.6 | **Schéma de principe** sur fond marine : 5 entrées (veille, réponses d'experts, simulations, rapports, lettres) → « Validation humaine » (comité, experts) → « Base commune BNI-AI » → 4 usages (assistant, actualités validées, historique des dossiers, journal d'audit) | Chaque bloc apparaît au moment où la voix le nomme ; les liens se tracent, puis des points verts y circulent | Fondu |
| 14 | La valeur | 2:34.0 → 2:46.8 | Quatre piliers (Accès, Sources, Collaboration, Contrôle) ; note de transparence | Piliers qui apparaissent avec chaque phrase | Fondu vers le fond crème |
| 15 | Signature | 2:46.2 → 2:57.7 | Fond crème, logo couleur Amen Invest, « BNI-AI », signature en deux lignes | Apparitions successives, puis fondu au noir | — |

**Éléments permanents pendant la démonstration (scènes 4 à 12) :**
- un badge « Prototype · données fictives · réponses simulées » ;
- un titre de scène en haut à gauche ;
- les sous-titres en bas, dans les marges de sécurité.

## Fonctionnalités montrées : réel ou illustratif

| Élément | Statut dans la vidéo |
|---|---|
| Tableau de bord, assistant, frappe et envoi d'une question, réponse avec références et catégorie de fiabilité | **Captures réelles du prototype.** La réponse est générée par le simulateur du prototype à partir d'un corpus fictif ; aucune IA réelle n'est appelée. Le badge et l'étiquette « fiabilité (simulée) » le rappellent. |
| Transmission à un expert, suivi de la demande, espace de l'expert | **Captures réelles** (fenêtre d'escalade ouverte, données de démonstration). |
| Validation par le comité, base documentaire | **Captures réelles** (fenêtre « Valider et intégrer » ouverte, sans confirmation). |
| Dossier client, simulateurs, intégration au rapport, rapport personnalisé et sa validation | **Captures réelles** (dossiers fictifs CLI-DEMO-001, 003 et 004). Le clic « Intégrer au rapport » est réellement effectué dans le prototype pendant la capture. |
| Schéma de centralisation (scène 13) | **Schéma de principe**, signalé comme tel. Il résume le circuit réellement implémenté : validation par le comité ou l'expert, base documentaire, réponses validées visibles par les collaborateurs, journal d'audit. |
| Fiches documentaires dispersées puis rangées (scènes 2 et 3) | **Illustration**, signalée par l'étiquette « Réf. démo » sur chaque fiche. |
| Connexion à un moteur d'IA et au corpus réel | **Perspective**, mentionnée comme telle dans la note de la scène 11 ; jamais montrée comme fonctionnelle. |
