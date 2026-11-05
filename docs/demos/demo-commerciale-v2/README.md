# Vidéo de démonstration commerciale BNI-AI, version 2 : « La journée d'Amine »

Copie retravaillée de `../demo-commerciale/`, qui reste **intacte**. Cette version vise une vidéo plus courte et plus rythmée :
- elle est racontée à travers un personnage, Amine ;
- elle met en avant la partie IA du prototype, présentée comme une **équipe d'agents simulés**.

## Livrables

| Fichier | Contenu |
|---|---|
| `bni-ai-demo-v2.mp4` | Vidéo finale, environ **2:36** (contre 2:58 en v1) : 1920 × 1080, 30 i/s, H.264 + AAC 48 kHz. Les sous-titres français sont incrustés dans l'image et fournis aussi en piste activable. |
| `bni-ai-demo-v2.srt` | Sous-titres au format SRT. |
| `src/` | Sources pour régénérer la vidéo ; même chaîne que la v1. |

## Ce qui change par rapport à la v1

| | Version 1 | Version 2 |
|---|---|---|
| Récit | Visite des fonctionnalités | La journée d'**Amine Ben Salah**, collaborateur (personnage fictif déjà présent dans le prototype), de 9 h 02 à 18 h. Amine est **dessiné en personnage de dessin animé** (SVG plat, animé : clignements, bouche synchronisée sur sa voix, regard vers l'horloge) et parle dans une bulle |
| Voix | Une voix de synthèse (Hortense, SAPI) | **Deux voix** OneCore : **Amine** (Paul), qui parle à la première personne, et une **narratrice** (Hortense). Pauses et débit réglés en SSML. |
| IA | Assistant uniquement | Une **scène dédiée « Dans le chatbot, une équipe d'agents IA »** : la question part vers l'**agent fiscal**, l'**agent juridique** et l'**agent réglementaire** ; l'**agent juge** vérifie que la réponse est valide et sourcée, sinon la question part chez un expert ; l'**agent de génération** prépare rapports et lettres pour les modules concernés. Ensuite, un repère « agent en action » s'affiche à chaque intervention d'un agent. |
| Écrans nouveaux | — | Veille réglementaire, analyse simulée d'un texte (résumé, impact, changements), réponse de l'IA transmise à l'expert (« Citée par l'IA »), génération puis édition d'un brouillon de lettre |
| Rythme | Fondus lents, 15 scènes | Scènes plus serrées, glissements latéraux entre écrans, zooms plus francs, horloge qui défile d'une scène à l'autre |
| Musique | Nappe et arpège | Tic-tac d'horloge (urgence), montée puis impact sur la révélation, pulsation pendant la démonstration, respiration sur le bilan d'Amine |
| Sous-titres | Texte seul | Le nom **« Amine »** précède ses répliques |

## Déroulé

| # | Scène | Voix | Contenu |
|---|---|---|---|
| 1 | Accroche (9 h 02) | Amine | Amine dessiné, inquiet, à son bureau ; grande horloge ; sa phrase mot à mot dans une bulle ; carte du personnage (« Personnage fictif du prototype ») |
| 2 | Le constat | Narratrice | Fiches « Réf. démo » dispersées ; « Des sources multiples. Une information dispersée. Et l'heure qui tourne. » |
| 3 | Révélation | Narratrice | Les fiches se rangent, puis « BNI-AI » apparaît sur l'impact musical |
| 4 | Dans le chatbot, une équipe d'agents IA | Narratrice | Schéma animé : chatbot → agents fiscal, juridique, réglementaire → agent juge (verdict « valide » ou « doute : expert ») → réponse ; agent de génération (rapport de conseil fiscal, lettre patrimoniale). Mention : « Agents simulés dans le prototype : aucun modèle d'IA réel n'est appelé. » |
| 5 | La question (9 h 04) | Amine | « Bonjour Amine » sur le tableau de bord, frappe de la question, envoi ; repère « Agents fiscal et réglementaire · cherchent dans le corpus » |
| 6 | La réponse (9 h 05) | Narratrice | Verdict du juge (catégorie et fiabilité simulées), réponse de l'agent fiscal, références citées |
| 7 | Quand le juge doute (10 h 30) | Amine | Catégorie 3 (« le juge le signale »), demande à un expert, suivi |
| 8 | Côté expert | Narratrice | Réponse proposée par l'IA, documents « Cités par l'IA », rédaction de l'expert |
| 9 | En coulisses | Narratrice | Agent réglementaire : veille (détecté, analysé, à valider), résumé et analyse d'impact simulés, « Valider et intégrer » par le comité |
| 10 | Le bilan fiscal (14 h 30) | Amine | Dossier guidé, déclaration préremplie, CEA, impôt sur la fortune, « Intégrer au rapport » (clic réel), résultat repris |
| 11 | Les brouillons (16 h 15) | Narratrice | Agent de génération : brouillon de lettre (simulé), puis relu par Amine ; recommandation du rapport ; « Validé par un expert fiscal » |
| 12 | Bilan (18 h 00) | Amine, dessiné, détendu | « Aujourd'hui, j'ai passé ma journée à conseiller. Pas à chercher. » |
| 13 | La valeur | Narratrice | Quatre piliers (Agents IA, Sources, Experts, Contrôle) et la note de transparence |
| 14 | Signature | Narratrice | Logo couleur, « BNI-AI », signature en deux lignes |

## Honnêteté de la démonstration

Les règles de la v1 sont conservées et étendues aux agents :
- **Agents :** le prototype ne contient pas d'agents au sens technique. Les « agents » de la vidéo sont un **nom donné aux fonctions IA simulées qui existent déjà dans le prototype** :
  - agents fiscal, juridique et réglementaire : réponses simulées de l'assistant, avec leurs sources ; l'agent réglementaire porte aussi la veille ;
  - agent juge : catégorie et score de fiabilité simulés qui décident entre réponse et transmission à un expert ;
  - agent de génération : brouillons de lettres et assemblage du rapport.

  Cette répartition décrit l'architecture visée ; dans le prototype, ces rôles ne sont pas des agents distincts.

  La vidéo le signale de trois façons :
  - la mention « simulé » sur chaque carte et sur chaque repère d'agent ;
  - le badge permanent « Prototype · données fictives · agents IA simulés » ;
  - la phrase « aucun modèle d'IA réel n'est appelé » et la note finale, qui présente de véritables agents IA comme une **perspective**.
- **Validation humaine :** chaque agent est montré sous validation humaine, conformément au circuit du prototype :
  - le comité valide les documents ;
  - l'expert répond aux questions escaladées ;
  - Amine relit les brouillons ;
  - l'expert fiscal valide le rapport.
- **Personnage :** Amine Ben Salah est un personnage fictif du prototype, signalé comme tel à l'écran (accroche, bilan, note finale). Les horaires de sa journée sont narratifs.
- **Aucun gain chiffré promis :** « J'ai passé ma journée à conseiller, pas à chercher » est une phrase de personnage, sans chiffre.
- **Données :** données fictives du prototype uniquement (CLI-DEMO, « Réf. démo », « FICTIF »).

## Régénérer la vidéo

Prérequis : ceux de la v1 (voir `../demo-commerciale/README.md`), avec en plus les voix OneCore **Paul** et **Hortense** (fr-FR), installées par défaut avec le pack de langue français de Windows.

```powershell
cd demo-commerciale-v2
powershell -ExecutionPolicy Bypass -File construire.ps1
```

Commandes de réglage : les mêmes qu'en v1.

```powershell
node src\capture.mjs ia-                 # recapturer seulement les écrans IA
powershell -ExecutionPolicy Bypass -File src\voix.ps1
.\.venv\Scripts\python src\timeline.py
node src\render.mjs --stills 33,72,112
node src\render.mjs --from 26 --to 44
```

- **Textes et répartition des voix :** `src/narration.json`, champ `speaker` (`amine` ou `narr`). Le champ `tts` accepte des pauses SSML (`<break time="200ms"/>`).
- **Cadrages, repères d'agent, horaires de la journée :** objet `SCREEN` dans `src/composition.html`, avec les champs `kicker.time` et `agent`.
