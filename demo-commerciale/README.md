# Vidéo de démonstration commerciale — BNI-AI

Vidéo de présentation de BNI-AI (Bibliothèque Normative Intelligente) pour Amen Invest, construite à partir des **vrais écrans du prototype** (`../maquettes/`).

Ce dossier est autonome : il ne modifie ni le prototype, ni ses données, ni l'application React.

## Livrables

| Fichier | Contenu |
|---|---|
| `bni-ai-demo.mp4` | Vidéo finale : 1920 × 1080, 30 i/s, H.264 + AAC 48 kHz, environ 2:58. Les sous-titres français sont incrustés dans l'image et aussi fournis en piste activable. |
| `bni-ai-demo.srt` | Sous-titres au format SRT, pour une plateforme de diffusion ou un remontage. |
| `script-narration.md` | Narration complète avec les repères de temps. |
| `storyboard.md` | Scènes, durées, visuels, mouvements, transitions ; ce qui est réel et ce qui est illustratif. |
| `src/` | Sources nécessaires à la régénération (voir ci-dessous). |

## Comment la vidéo est fabriquée

```
maquettes/*.html ──capture.mjs──▶ build/captures/*.jpg + captures.json (zones à cadrer)
narration.json ────voix.ps1─────▶ build/voix/n01…n12.wav (voix Windows fr-FR)
scenes.json + voix ─timeline.py─▶ build/timeline.json, build/bni-ai-demo.srt, build/audio.wav (voix + musique)
composition.html ──render.mjs───▶ 5 331 images 1080p ──ffmpeg──▶ bni-ai-demo.mp4
```

- **`src/cdp.mjs`** : pilote Edge (ou Chrome) sans interface via le protocole DevTools. Aucune dépendance npm.
- **`src/capture.mjs`** : ouvre chaque écran du prototype, reproduit les interactions (nouvelle conversation, frappe de la question, envoi, ouverture des fenêtres d'escalade et de validation) et capture en 1920 × 1080 à densité ×2. Il enregistre aussi les rectangles des zones à mettre en évidence.
- **`src/narration.json`** : texte de chaque segment. Le champ `text` sert aux sous-titres ; le champ `tts` est la variante adaptée à la prononciation de la synthèse vocale.
- **`src/voix.ps1`** : synthèse vocale avec la première voix française installée (Microsoft Hortense ici).
- **`src/scenes.json`** : durée de chaque scène et moment où la voix commence.
- **`src/timeline.py`** :
  - calcule la chronologie à partir de la durée réelle de chaque phrase ;
  - découpe les sous-titres ;
  - mixe la voix et la musique, en baissant la musique sous la voix.
- **`src/musique.py`** : musique d'ambiance générée par programme (nappe, arpège, pulsation discrète, réverbération). Aucun échantillon externe, donc aucun droit à gérer.
- **`src/composition.html`** : la composition vidéo. `render(t)` dessine l'image à l'instant t : caméra virtuelle sur les captures, mises en évidence, curseur, textes, sous-titres. Elle est déterministe : aucune animation CSS.
- **`src/render.mjs`** : appelle `render(t)` image par image, capture chaque image et l'envoie à ffmpeg (`libx264 -crf 17`, `loudnorm` à −16 LUFS, piste de sous-titres `mov_text`).

## Régénérer la vidéo

Prérequis :
- Windows 10 ou 11, avec une voix française installée (Paramètres › Heure et langue › Voix) ;
- Microsoft Edge (ou Chrome, via la variable `BROWSER`) ;
- Node.js 18 ou plus récent ;
- Python 3.10 ou plus récent ;
- un accès Internet au premier lancement (polices Google Fonts, paquets Python).

```powershell
cd demo-commerciale
powershell -ExecutionPolicy Bypass -File construire.ps1
```

Le script crée `.venv` et y installe `requirements.txt` : `imageio-ffmpeg` (qui fournit le binaire ffmpeg), `numpy` et `scipy`. Il enchaîne ensuite les captures, la voix, la chronologie et le rendu. Comptez 20 à 30 minutes.

Commandes utiles pendant un réglage :

```powershell
node src\capture.mjs dash assist          # recapturer seulement certains écrans (préfixes)
.\.venv\Scripts\python src\timeline.py   # après une modification de scenes.json ou de la voix
node src\render.mjs --stills 30,47.5     # images de contrôle PNG dans build\stills\
node src\render.mjs --from 40 --to 52    # extrait rapide avec le son : build\extrait.mp4
```

- **Modifier un cadrage ou une mise en évidence :** objet `SCREEN` dans `src/composition.html`. Les horaires y sont relatifs au début de la scène.
- **Modifier une durée :** `src/scenes.json`, puis relancer `timeline.py`.
- **Modifier un texte :** `src/narration.json`, puis relancer `voix.ps1` et `timeline.py`.

## Remplacer la voix

La voix Hortense est une voix de synthèse de travail. Pour une version officielle :
1. Enregistrer une voix off sur `script-narration.md`, un fichier par segment.
2. Les exporter en WAV mono 48 kHz 16 bits sous les noms `build/voix/n01.wav` à `n12.wav`.
3. Ajuster si besoin les durées dans `src/scenes.json`, puis lancer `timeline.py` et `render.mjs`.

La chronologie s'adapte automatiquement à la durée réelle de chaque phrase : les sous-titres et le placement de la voix suivent.

## Honnêteté de la démonstration

- **Données :** toutes les données visibles sont les données fictives du prototype (clients CLI-DEMO, références « Réf. démo » et « FICTIF », noms de collaborateurs fictifs). Aucune donnée réelle ni confidentielle.
- **Assistant :** ses réponses sont produites par le simulateur du prototype ; aucune IA réelle n'est appelée. Un badge le rappelle pendant toute la démonstration, et la scène « La valeur » présente la connexion à un moteur d'IA et au corpus réel comme une perspective.
- **Chiffres :** aucun gain chiffré n'est annoncé. Les seuls montants visibles viennent des écrans du prototype (simulateur CEA appliqué à un dossier fictif).
