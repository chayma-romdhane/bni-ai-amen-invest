# Vidéo de démonstration commerciale BNI-AI, version 3 : v1 + agents IA

Copie de `../demo-commerciale/` (v1), qui reste **intacte**, comme `../demo-commerciale-v2/`. Cette version garde le récit, la voix (Hortense), le rythme et la musique de la v1, et ajoute la partie IA présentée comme une **équipe d'agents simulés**.

## Livrables

| Fichier | Contenu |
|---|---|
| `bni-ai-demo-v3.mp4` | Vidéo finale, environ **3:41** : 1920 × 1080, 30 i/s, H.264 + AAC 48 kHz. Les sous-titres sont incrustés et fournis aussi en piste activable. |
| `bni-ai-demo-v3.srt` | Sous-titres au format SRT. |
| `src/` | Sources pour régénérer la vidéo ; même chaîne que la v1 (voir `../demo-commerciale/README.md`). |

## Ce qui change par rapport à la v1

| | Version 1 | Version 3 |
|---|---|---|
| Après la révélation | Tableau de bord | Nouvelle scène **« Une équipe d'agents IA »** (schéma animé), puis tableau de bord |
| Scène 9 | Comité : nouveauté, « Valider et intégrer », base documentaire | Scène **« Agent veille et impact »** : veille réglementaire, résumé et analyse d'impact, « Valider et intégrer » par le comité, encadré « Impact potentiel pour Amen Invest » dans les actualités du collaborateur |
| Centralisation | Entrée « Textes de la veille » | Entrée « Veille et analyse d'impact » |
| Valeur | Accès, Sources, Collaboration, Contrôle | **Agents IA**, Sources, Experts, Contrôle |
| Badge | « réponses simulées » | « agents IA simulés » |

Les autres écrans de démonstration n'affichent **pas** de repère « agent en action » : c'est un choix délibéré.

### Le schéma des agents

- **Dans l'assistant :**
  - la question part vers l'**agent fiscal**, l'**agent juridique** et l'**agent réglementaire** ;
  - l'**agent juge** vérifie que la réponse est valide et sourcée, sinon un **expert** juridique ou fiscal prend le relais.
- **À côté, au service des modules :** ces trois agents ne sont **pas reliés à l'assistant**.
  - **Agent de génération** : brouillons de rapports et de lettres, relus par le collaborateur ;
  - **Agent de recommandations** : avantages fiscaux et optimisations du rapport, validées par un expert fiscal ;
  - **Agent veille et impact** : nouveaux textes, résumé et analyse d'impact, validés par le comité des risques.

## Honnêteté de la démonstration

Le prototype ne contient pas d'agents au sens technique. Chaque « agent » est le nom donné à une **fonction simulée qui existe déjà dans les maquettes** :

| Agent | Fonction simulée du prototype |
|---|---|
| Fiscal, juridique, réglementaire | Réponses simulées de l'assistant, avec leurs sources |
| Juge | Catégorie et score de fiabilité simulés ; transmission à un expert |
| Génération | Brouillons de lettres patrimoniales et assemblage du rapport |
| Recommandations | Recommandations d'avantages fiscaux et d'optimisation du rapport |
| Veille et impact | Veille simulée (`comite-veille`), résumé et analyse d'impact simulés (`comite-nouveautes`), impact affiché dans `collab-actualites` |

Cette répartition décrit l'architecture visée. La vidéo le signale de plusieurs façons :
- la mention « simulé » sur chaque carte d'agent ;
- la phrase « aucun modèle d'IA réel n'est appelé » ;
- le badge permanent ;
- la note finale, qui présente de véritables agents comme une **perspective**.

Chaque agent apparaît sous validation humaine : collaborateur, expert ou comité des risques. Les données sont uniquement les données fictives du prototype.

## Régénérer la vidéo

```powershell
cd demo-commerciale-v3
powershell -ExecutionPolicy Bypass -File construire.ps1
```

Commandes de réglage (les mêmes qu'en v1) :

```powershell
node src\capture.mjs ia- actu            # recapturer les écrans veille, analyse, actualités
powershell -ExecutionPolicy Bypass -File src\voix.ps1
.\.venv\Scripts\python src\timeline.py
node src\render.mjs --stills 42,60,121,205
```

- **Schéma des agents :** fonction `init` (bloc `#s-agents`) et branche `agents` de `render` dans `src/composition.html`. Les apparitions sont calées sur les mots de la narration (`cue`).
- **Scène veille :** entrée `veille` de l'objet `SCREEN`.
