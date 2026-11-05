# Système de design BNI-AI

Référence de travail pour étendre la refonte. Calibré sur le tableau de bord collaborateur (`src/pages/collaborateur/DashboardPage.tsx`).
Couleurs estimées à partir du site et du logo Amen Invest : **non officielles**.

## Fondations

| Élément | Règle | Où |
|---|---|---|
| Couleurs | Marine `#012958` (structure, titres) · Bleu `#1E3B89` (liens, focus, module Conseil) · Vert `#15771F` (action principale uniquement) · Vert logo `#229538` (accent non textuel : filets, pastilles) · Fond papier `#F6F4EF` · Surfaces blanches | `tailwind.config.js` (`amen.*`), `src/index.css` (`--navy`, `--blue`…) |
| États | Succès vert · À suivre ocre `#9A6417` · Erreur/refus rouge `#B42318`. Toujours accompagnés d’un libellé, jamais décoratifs | `Badge`, `Callout`, `ReliabilityMark` |
| Typographie | Source Serif 4 : titres et chiffres clés (`.ds-h1/2/3`, `.ds-num`) · IBM Plex Sans : interface · Petites capitales espacées pour les surtitres (`.ds-overline`) | `src/index.css` |
| Espacements | Échelle de 4 px ; 28–32 px entre blocs d’une page ; 20–24 px de marge interne des panneaux (20 px sur mobile) | `--space-*` |
| Bordures et rayons | Filets `#E4DFD5` (contours) / `#EEEAE2` (séparateurs internes) · rayon 8 px (contrôles), 12 px (panneaux), 16 px (bandeau d’accueil) | `.ds-panel`, `rounded-2xl` |
| Élévation | `shadow-panel` presque imperceptible sur les panneaux ; `shadow-hero` réservé au bandeau d’accueil ; `shadow-card` aux menus et fenêtres | `tailwind.config.js` |
| Contrôles | Hauteur 40 px, focus = bordure bleue + halo bleu 15 % ; bouton désactivé = fond neutre (pas de vert délavé) | `ui/button`, `ui/input`, `AskBox` |
| Mouvement | Apparition décalée une seule fois (`animate-rise`), comptage des indicateurs ; tout est coupé si l’utilisateur réduit les animations | `index.css`, `useCountUp` |

## Composants réutilisables (3 rôles)

| Composant | Usage |
|---|---|
| `DashboardHero` | Bandeau marine d’accueil : salutation + **action principale du rôle** ; colonne « Le point du jour » ; rail d’accès rapides en pied. Un seul par page. |
| `AskBox` | Saisie d’une question à l’assistant (dashboard, puis page Assistant). |
| `KpiStrip` | Bandeau d’indicateurs (4 ou 5) ; libellés sur 2 lignes réservées ; `attention` = pastille ocre. |
| `QuickLinks` | Accès rapides, en colonne (`stack`) ou en rail (`rail`). Le module Conseil patrimonial est toujours en bleu. |
| `SectionHeader` | Titre de panneau + compteur (masqué à 0) + lien « voir tout ». |
| `UnderlineTabs`, `DataTable` | Filtres en onglets soulignés, tableaux au langage commun. |
| `WorkList` / `WorkListItem` | Listes de travail cliquables (files du comité, questions de l’expert). |
| `Callout` | Message contextuel (info, à suivre, erreur, succès). |
| `ReliabilityMark`, `*StatusBadge` | Fiabilité d’une réponse ; statuts d’expertise, de nouveautés, de réponses. |

### Application prévue par rôle

| Rôle | Action principale dans `DashboardHero` | « Le point du jour » | Corps de page |
|---|---|---|---|
| Collaborateur | Poser une question (`AskBox`) | Compléments demandés, réponses reçues | Actualités, activités, réponses d’experts |
| Comité des risques | Files à traiter (nouveautés, demandes, comptes) en `WorkList` | Éléments en attente les plus anciens | Décisions récentes (`DataTable`), veille |
| Expert juridique / fiscal | Questions assignées à traiter | Échéances, compléments reçus | Historique de réponses |

## Langage de l’assistant (à appliquer ensuite)

- Saisie : `AskBox`, identique au dashboard.
- Question de l’utilisateur : `.ds-user-query` (encadré papier, pas de bulle marine).
- Réponse : `.ds-answer` avec `.ds-answer__head` (`ReliabilityMark` + score), `.ds-answer__body`, sources numérotées (`.ds-cite` dans le texte, `.ds-source` en liste), `.ds-answer__foot` (actions : demander un avis d’expert…).

## Langage des tableaux (à appliquer ensuite)

- `DataTable` / `.ds-table` : en-tête en bandeau papier, libellés en petites capitales, lignes de 14 px de marge verticale, survol papier.
- Colonnes : texte à gauche, statuts sans retour à la ligne, dates et montants à droite (`.ds-cell-num`).
- Mobile : les colonnes secondaires se replient sous la première (cf. activités du dashboard) plutôt qu’un défilement horizontal.
- Vide : `DataTableEmpty`, phrase explicite.
