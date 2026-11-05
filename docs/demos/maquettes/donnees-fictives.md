# Données fictives des maquettes BNI-AI

Toutes les personnes, références, scores, dates et réponses ci-dessous sont **fictifs**, créés pour la démonstration.
Ce document recense ce que les maquettes affichent, sa correspondance avec `src/data/seed.ts`, et les ajustements à prévoir lors de l'intégration React. **`seed.ts` n'a pas été modifié.**

Date de référence des maquettes : lundi 26 octobre 2026.

## Références des demandes d'expertise

Le store génère des identifiants internes du type `exp-<aléatoire>` (`uid('exp')`), et `seed.ts` utilise `exp-1` et `exp-2`. Les maquettes affichent une **référence lisible** `EXP-xxxx`, numérotée dans l'ordre de création.

| Référence | Id interne | Existe dans `seed.ts` ? | Collaborateur | Objet | Statut | Créée | Remarque |
|---|---|---|---|---|---|---|---|
| EXP-0127 | à créer (`exp-demo-0127`) | Non | Amine Ben Salah (`u-col-1`) | Traitement des dividendes dans la déclaration annuelle | `reponse_apportee` (répondue le 12 oct.) | avant le 12 oct. | Réponse d’Inès Bouaziz (`u-exp-f-1`), 2 sources |
| EXP-0131 | à créer (`exp-demo-0131`) | Non | Amine Ben Salah | Durée de conservation des pièces d'identification client | `reponse_apportee` (répondue le 24 oct.) | avant le 19 oct. | Réponse de Karim Jlassi (`u-exp-j-1`), 3 sources |
| EXP-0139 | `exp-1` | **Oui** | Amine Ben Salah | Procédure interne en cas de suspicion LAB/FT | `assignee` | 19 oct. | Fiabilité 0,38 ; assignée à Karim Jlassi |
| EXP-0142 | `exp-2` | **Oui** | **Sarra Trabelsi (`u-col-2`)** | Plafond CEA du scénario de démonstration | `en_attente_comite` | 22 oct. 14:30 | Propriétaire inchangé (décision du 26 oct.) ; n'apparaît pas dans l'espace d'Amine |
| EXP-0143 | à créer (`exp-demo-0143`) | Non | Amine Ben Salah | Plafond CEA applicable pour un couple marié | `en_attente_comite` | 22 oct. 16:05 | **Demande distincte** ajoutée pour montrer, côté Amine, une demande en attente du comité ; fiabilité 0,64, domaine fiscal |

Pourquoi EXP-0143 est nécessaire : dans `seed.ts`, Amine n'a qu'une demande (`exp-1`, déjà assignée). Sans EXP-0143, le tableau de bord ne pourrait pas montrer l'étape « En attente de validation du comité » du parcours 2 depuis l'espace collaborateur.

## Questions d'Amine affichées

| Question | Date | Fiabilité | Catégorie | Existe dans `seed.ts` ? |
|---|---|---|---|---|
| Fiscalité des plus-values — titres cotés | 18 oct. | 92 % | 1 · Réponse confirmée | Oui (`conv-1`) |
| Plafond CEA applicable pour un couple marié | 19 oct. | 64 % | 2 · Validation nécessaire | Non (escaladée en EXP-0143) |
| Procédure interne en cas de suspicion LAB/FT sur un dossier client | 19 oct. | 38 % | 3 · À soumettre à un expert | Non (escaladée en EXP-0139) |
| Délai de transmission des états trimestriels au CMF | 21 oct. | 86 % | 1 · Réponse confirmée | Non |

## Indicateurs du tableau de bord

Valeurs **écrites en dur** dans la maquette (mention visible au-dessus de la bande). En React, elles seront **calculées** à partir des données :

| Indicateur | Valeur maquette | Calcul prévu en React |
|---|---|---|
| Questions posées | 14 (dont 3 ces 7 derniers jours) | messages utilisateur des conversations de l'utilisateur connecté |
| Réponses confirmées | 9 sur 14 | réponses de catégorie 1 |
| Questions en attente d'expertise | 2 (1 au comité, 1 chez un expert) | demandes de l'utilisateur aux statuts `en_attente_comite`, `assignee`, `en_cours`, `complements_demandes` |
| Nouveautés réglementaires récentes | 3 | nouveautés `valide` ou `integre` (la fenêtre « récente » reste à définir) |
| Réponses validées par les experts | 2 (dernière le 24 oct.) | demandes de l'utilisateur au statut `reponse_apportee` |

## Ajustements à prévoir dans `seed.ts` (non effectués)

1. Ajouter un champ `reference` (`EXP-0127`…) aux demandes d'expertise, avec une numérotation séquentielle pour les nouvelles demandes ; conserver l'`id` interne.
2. Donner la référence `EXP-0139` à `exp-1` et `EXP-0142` à `exp-2`, sans changer le propriétaire de `exp-2`.
3. Créer `exp-demo-0127`, `exp-demo-0131` (statut `reponse_apportee`, avec `expertAnswer`, `answeredAt` et des sources) et `exp-demo-0143` (statut `en_attente_comite`).
4. Ajouter les conversations d'Amine listées ci-dessus, et d'autres, pour atteindre des indicateurs cohérents.
5. Renommer les libellés pour suivre le cahier des charges : « Confirmée (démo) » → « Réponse confirmée », « À vérifier » → « Validation nécessaire », « À transmettre à un expert » → « À soumettre à un expert » (`utils/reliability.ts`).

## Notifications fictives

Elles sont définies dans `assets/bni.js` (`NOTIFS`), par rôle. Au lot 0, un clic marque la notification comme consultée et affiche son détail, sans navigation. L'ouverture de l'élément concerné est prévue au lot 2.

## Fichier de référence figé

`tableau-de-bord-collaborateur.html` est la première maquette, conservée comme référence visuelle. Elle n'est plus mise à jour : elle contient encore d'anciennes données (EXP-0142 attribuée à Amine, « K. Haddad »…) qui ne font pas foi.

## Comptes et inscription (lot 1)

| Compte | Rôle | Statut | Utilisation dans les maquettes |
|---|---|---|---|
| amine.bensalah@ameninvest.com.tn | Collaborateur (`u-col-1`) | actif | Compte démo, redirigé vers le tableau de bord collaborateur |
| nabil.gharbi@ameninvest.com.tn | Comité des risques (`u-com-1`) | actif | Compte démo, espace prévu au lot 3 |
| karim.juridique@experts.tn | Expert juridique (`u-exp-j-1`) | actif | Compte démo, espace prévu au lot 4 |
| ines.fiscale@experts.tn | Expert fiscal (`u-exp-f-1`) | actif | Compte démo, espace prévu au lot 4 |
| nouveau.expert@cabinet.tn | Expert juridique (`u-exp-pending`) | en attente | Teste le message « compte en attente » ; sert aussi d'exemple à la confirmation d'inscription (`inscription.html#confirmation`) |

- Mot de passe de démonstration commun : `Demo2026!` (repris de `seed.ts`).
- Matricules autorisés (`AUTHORIZED_EMPLOYEES`) : AI-1001 et AI-1002 (collaborateurs), AI-2001 et AI-2002 (comité des risques).
- Session simulée des maquettes : clé `bni-maquette-session`, dans `sessionStorage` (onglet) ou dans `localStorage` si « Se souvenir de moi » est coché. Le sélecteur de démonstration mémorise toujours la session, comme `loginAs`.

Points à trancher pour React (le code actuel ne les gère pas) :
1. Le matricule n'est pas comparé au nom ni à l'e-mail saisis. Rien n'empêche deux comptes d'utiliser le même matricule avec deux e-mails différents.
2. Après l'inscription d'un employé, le code ouvre directement la session et redirige. La maquette affiche d'abord un récapitulatif (rôle attribué), puis un bouton « Accéder à mon espace ».

## Espace collaborateur (lot 2)

Les données sont dans `assets/data-collab.js` et partagées par toutes les pages.
- **14 questions d'Amine** : 9 en catégorie 1, 3 en catégorie 2, 2 en catégorie 3 ; 3 posées ces 7 derniers jours. Les scénarios demandés y figurent : réponse confirmée, validation nécessaire (avec un texte remplacé), sujet sensible, question sans source, question et réponse en arabe, question en français avec source originale en arabe.
- **12 nouveautés validées**, dont 3 de `seed.ts` (nov-1, nov-2, nov-6) et 9 ajoutées (`nov-d1` à `nov-d9`), couvrant les 7 autorités demandées et les 5 domaines. « Récentes » = publiées ces 6 derniers mois, soit 3. **Proposition de règle à valider.**
- Les extraits, articles et références sont tous fictifs. Les liens « source officielle » ouvrent la page d'accueil de l'autorité.
- À ajouter dans les types React : sur une source, `article` (passage), `textStatus` (en vigueur / remplacé / abrogé) et `version`. Le type `SourceRef` actuel ne les contient pas.

## Espace comité (lot 3)

Les données et l'état simulé sont dans `assets/data-comite.js`.
- **Veille** : nov-3 et nov-4 (de `seed.ts`), et nov-p1 à nov-p3 (ajoutés). nov-p3 remplace nov-d3, ce qui permet de montrer une comparaison de versions. nov-3 est comparé à une version 2025 fictive.
- **Demandes d'expertise** : EXP-0142 (Sarra, `exp-2`) et EXP-0143 (Amine) à approuver ; EXP-0136 (Sarra) refusée, ajoutée pour l'historique.
- **Comptes** : Hedi Chaabane en attente (`u-exp-pending`) ; Mourad Ben Amor refusé, ajouté pour l'historique.
- **Journal d'audit** : 16 entrées cohérentes avec les données, dont les 2 de `seed.ts` (aud-1, aud-2).
- Les décisions prises pendant la démonstration sont propagées dans l'onglet par `sessionStorage` (clés `bni-maquette-comite`, `bni-maquette-published` et `bni-maquette-exp-status`). Elles apparaissent dans le journal d'audit, l'historique des décisions, les actualités du collaborateur, le suivi de ses demandes et la connexion de l'expert accepté.
- **Limite connue** : un expert accepté peut se connecter, mais son profil affiche celui de Karim Jlassi (un seul compte de démonstration par rôle).

## Espace expert (lot 4)

Les pages sont communes aux deux experts. Le rôle vient de l'adresse (`?role=expert_juridique` ou `?role=expert_fiscal`) ou de la session ; il est transmis automatiquement aux liens internes.
- **Demandes ajoutées pour alimenter les files de travail** (toutes de Sarra Trabelsi, déjà approuvées par le comité, avec leurs entrées d'audit) :
  - EXP-0141 : rachat de parts d'OPCVM, assignée à Inès Bouaziz ;
  - EXP-0140 : conservation des ordres passés par téléphone, en cours, brouillon de Karim Jlassi ;
  - EXP-0138 : plus-value sur un compte joint, en cours, brouillon d'Inès Bouaziz ;
  - EXP-0137 : transfert de titres, compléments demandés par Karim Jlassi.
- **Conséquences sur les compteurs du comité** : « Décisions récentes » passe à 8, le journal d'audit compte 23 entrées de départ et l'historique des décisions 12.
- **Priorité** (filtre de la file) : règle proposée, à valider. Elle est haute si la fiabilité simulée est inférieure à 50 % ou si le sujet relève de la conformité. Le cahier des charges demande ce filtre sans en définir la règle.
- **Actions de l'expert** (brouillon, envoi, complément, classement) : mêmes statuts que `useAppStore.expertAction`. Elles alimentent le journal d'audit et le suivi du collaborateur. Une réponse envoyée est marquée « capitalisée ».
- **Paramètres fiscaux** : valeurs de `seed.ts` (plafond CEA de 100 000 TND, repris du simulateur public d'Amen Invest, taux d'impôt sur la fortune de 0,5 %, barème IR en 4 tranches), au statut « À vérifier ». À ajouter dans le type React `FiscalParams` : pour chaque paramètre, un statut (à vérifier / modifié / validé), une source, l'auteur et la date de validation. Le type actuel ne gère qu'une date de mise à jour globale.

## Lettres patrimoniales (lot 5)

Les données sont dans `assets/data-lettres.js`.
- **let-1** (validée) et **let-2** (brouillon) : reprises de `seed.ts`. Le texte de let-1 a été étoffé et ses mentions de prudence harmonisées.
- **Lettres ajoutées** :
  - let-3 : Septembre 2026, archivée ;
  - let-4 : T3 2026 « Clientèle privée », de Sarra Trabelsi, en attente de validation ;
  - let-5 : lettre personnalisée pour le dossier CLI-DEMO-001 (Mohamed Karray), brouillon.
- **Validation** (décisions du 26 oct. 2026, mises à jour au lot 5) :
  - le collaborateur peut **valider lui-même ses propres lettres**, comme le permet déjà le code ;
  - il peut aussi les soumettre au comité des risques, qui valide les lettres soumises ;
  - il ne peut pas valider la lettre d’un autre auteur ;
  - **une lettre soumise n’est plus modifiable**, seul un brouillon l’est. **Écart avec le code actuel** : `LetterWizardPage.tsx` permet de modifier une lettre en attente de validation, à corriger en React.
- **Listes de choix proposées** (le code utilise des champs libres) : public cible (4 valeurs), type de lettre (standard ou personnalisée), éléments patrimoniaux (4 rubriques). À valider.
- **Génération** : simulée à partir des nouveautés et des éléments choisis. Pour une lettre en arabe, seul le sens de lecture est appliqué ; le texte reste en français.
- **Ordre des sections** : nouveau champ `order` (le type `PatrimonialLetter` n'en a pas), nécessaire pour réorganiser les sections.

## Conseil patrimonial et fiscal (lot 6)

Les données et le moteur de calcul sont dans `assets/data-conseil.js`.
- **Dossiers** :
  - CLI-DEMO-001 Mohamed Karray et CLI-DEMO-002 Fatma Sassi : repris de `seed.ts` et détaillés ligne par ligne. Les totaux sont identiques (revenus 85 000 + 12 000 + 4 500 ; patrimoine 620 000).
  - **CLI-DEMO-001 passe au statut « En attente de validation »** (dans `seed.ts` : « Simulation effectuée »), pour alimenter la validation par l'expert fiscal.
  - Ajoutés : CLI-DEMO-003 Hichem Ben Youssef (rapport validé par Inès Bouaziz) et CLI-DEMO-004 Rim Chaouachi (non-résidente, simulation effectuée).
- **Calculs** : ils utilisent **uniquement** les paramètres fiscaux du lot 4, avec leur statut affiché. **Écart volontaire avec `services/taxDemo.ts`**, qui invente trois règles :
  - un abattement de 5 % plafonné à 5 000 TND ;
  - une exclusion forfaitaire de 10 % du patrimoine plafonnée à 50 000 TND ;
  - un avantage CEA de 10 % des versements.

  Ces règles ne doivent pas être conservées en React, car le cahier des charges interdit de fabriquer des barèmes. En conséquence :
  - l'impôt simulé de CLI-DEMO-001 est de 30 325 TND, au lieu de 24 500 dans `seed.ts` ;
  - une exclusion du patrimoine n'est appliquée que si le conseiller la justifie ;
  - l'avantage CEA n'est pas calculé.
- **Hypothèse affichée** : tous les revenus retenus sont soumis au même barème de démonstration ; leur régime réel est à vérifier.
- **Comparaison de scénarios** : « avec ou sans la cession de titres », calculée sur le barème de démonstration.
- **Types de déclaration** (repris de `DeclarationPage.tsx`) : annuelle, plus-values, non-résident. Les champs affichés dépendent du type.
- **Validation des rapports** : par l'expert fiscal, avec attestation obligatoire. Le comité consulte en lecture seule.
