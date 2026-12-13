# Contrats d'interface : piste Plateforme (Chayma → Yassmine)

Complète `docs/contrats.md` (section 1 : données, côté Yassmine). Ce document fige ce que la piste
**Plateforme et IA** offre à la piste **Connaissance** : rôles et jeton, journal d'audit, workflow de
validation, messages WebSocket. Les types Python sont dans `ai-service/contracts/`
(`plateforme.py`, `messages_ws.py`) et leurs bouchons dans `stubs.py`.
Toute modification se fait à deux (PR relue par les deux).

Légende : **[CDC]** = imposé par le cahier des charges ; **[Décision]** = proposition à valider
en relecture de la PR (liste en §7).

## 1. Rôles, comptes et jeton

- **Profils [CDC §8.2]** : `collaborateur`, `expert`, `comite_risques`. Un expert a une spécialité
  (`juridique` ou `fiscale`) et pas de matricule ; un employé a un matricule et pas de spécialité.
  L'interface actuelle distingue 4 rôles (`expert_juridique`, `expert_fiscal`) : elle les déduit de
  `role` + `specialite`.
- **Statuts de compte** : `actif`, `en_attente` (expert pas encore accepté : connexion refusée),
  `inactif`. Un compte expert refusé n'est **pas créé** [CDC] (l'interface a un statut `refuse` :
  à supprimer).
- **Mots de passe** : Argon2 [CDC §9.1]. Aucun mot de passe en clair ni dans les journaux.
- **Jeton [Décision]** : JWT signé (HS256, secret dans `.env`), envoyé en `Authorization: Bearer`.
  Contenu (`JetonClaims`) : `sub` (id utilisateur), `role`, `specialite`, `iat`, `exp`. Durée 8 h, pas
  de jeton de rafraîchissement pour le MVP.
- **Utilisateur courant** : `UtilisateurCourant` (id, email, prénom, nom, rôle, spécialité,
  matricule, statut). Les services reçoivent cet objet, jamais le jeton brut.

### Les 6 règles du CDC (§8.2), à couvrir par des tests en 1.2

| Règle | Cas | Résultat attendu |
|---|---|---|
| R1 | Matricule absent de la liste des employés | Refus « Matricule non reconnu » |
| R2 | Matricule déjà associé à un compte | Refus « Compte existant », redirection vers la connexion |
| R3 | Matricule dans la liste du comité | Compte créé, profil `comite_risques` |
| R4 | Matricule dans la liste des employés seulement | Compte créé, profil `collaborateur` |
| R5 | Demande d'expert (nom, prénom, mail, spécialité, mot de passe) | Compte `en_attente` ; message « Votre demande a été transmise au comité des risques » ; connexion impossible tant qu'en attente ; notification au comité |
| R6 | Décision du comité sur une demande d'expert | Accepté : compte `actif` + mail « Votre compte est activé » ; refusé : mail de refus, compte non créé |

Routes prévues (livrées par la carte 1.2, préfixe `/api/v1`) : `POST /auth/inscription/employe`,
`POST /auth/inscription/expert`, `POST /auth/connexion`, `GET /auth/moi`,
`GET /comptes-experts` (comité), `POST /comptes-experts/{id}/accepter|refuser` (comité).

### Droits par route [Décision, carte 1.2 : en place]

| Accès | Routes |
|---|---|
| Public | `/health*`, `POST /auth/inscription/employe`, `POST /auth/inscription/expert`, `POST /auth/connexion` |
| Tout compte actif connecté (collaborateur, expert, comité) | `GET /auth/moi`, `GET /referentiels`, `POST /recherche`, `POST /questions`, `GET /jobs/{id}`, lecture des documents (`GET /documents`, `/documents/{id}`, `/passages`, `/relations`, `/fichier`) |
| Comité seulement | `POST /documents` (dépôt), `PATCH /documents/{id}`, `POST /documents/{id}/publication`, `GET /comptes-experts`, `POST /comptes-experts/{id}/accepter` et `/refuser` |

Règle 4 de `CLAUDE.md` : un collaborateur ou un expert ne voit que les documents `publie`. Le serveur
force ce filtre : la liste ne contient jamais de document `en_attente` pour eux (un filtre
`statut_publication=en_attente` renvoie une liste vide), et le détail, le fichier, les passages et les
relations d'un document `en_attente` répondent `404 document_introuvable`, comme s'il n'existait pas.
Seul le comité voit aussi les documents `en_attente`. Les routes propres à l'expert (file de réponses à
corriger) arrivent avec la carte 4.2.

Le contrôle est une dépendance FastAPI (`utilisateur_courant`, `exiger_roles`, `comite_requis` dans
`backend/app/comptes/dependances.py`), appliquée à chaque routeur : une nouvelle route ajoutée à un
routeur protégé l'est donc automatiquement. Un appel anonyme reçoit `401` avant toute validation du
corps (jamais `422`). Les tests de `backend/tests/comptes/test_droits.py` parcourent toutes les routes avec
un compte de chaque profil ; en ajoutant une route, ajouter sa ligne à la liste `ROUTES` de ce fichier.

Les e-mails d'activation ou de refus et les notifications du comité sont envoyés par le backend. Sans
`SMTP_HOST`, les e-mails sont seulement écrits dans les logs ; en développement, le profil Docker `mail`
(Mailpit) les affiche sur http://localhost:8025.

### Réponses d'erreur de l'authentification [carte 1.2]

Format unique `{code, message, details}` (voir `docs/contrats.md`). Un jeton se transmet en
`Authorization: Bearer <jeton>`.

| Route | Statut | `code` | Cas |
|---|---|---|---|
| `POST /auth/inscription/employe` | 403 | `matricule_non_reconnu` | R1 : matricule absent de la liste |
| | 409 | `compte_existant` | R2 : matricule déjà associé (`details.redirection` = `connexion`) |
| | 409 | `email_deja_utilise` | adresse déjà prise (comparée en minuscules) |
| | 422 | (format FastAPI) | donnée invalide : e-mail, mot de passe de 8 à 128 caractères, prénom et nom d'au moins 2 caractères |
| `POST /auth/inscription/expert` | 409 | `email_deja_utilise` | adresse déjà prise (employé, demande en attente ou expert) |
| | 422 | (format FastAPI) | donnée invalide : e-mail, spécialité (`juridique` ou `fiscale`), mot de passe, prénom, nom |
| `POST /auth/connexion` | 401 | `identifiants_incorrects` | e-mail inconnu **ou** mot de passe faux (même réponse) |
| | 403 | `compte_en_attente` | R5 : expert pas encore accepté (révélé seulement avec le bon mot de passe) |
| | 403 | `compte_inactif` | compte désactivé |
| `GET /auth/moi` et routes protégées | 401 | `non_authentifie` | pas de jeton |
| | 401 | `jeton_invalide` | jeton illisible, mal signé, ou compte supprimé ou désactivé depuis |
| | 401 | `jeton_expire` | jeton de plus de 8 h |
| | 403 | `acces_refuse` | compte actif, mais profil non autorisé pour cette route (ex. collaborateur sur `GET /comptes-experts`) |
L'inscription d'un employé renvoie `201` et l'utilisateur créé, sans jeton : l'interface appelle ensuite
`POST /auth/connexion`. Le journal d'audit reçoit `compte.cree` (à l'inscription) et `connexion.reussie`,
jamais le mot de passe.

### Comptes experts et décision du comité

`POST /auth/inscription/expert` (public) reçoit `prenom`, `nom`, `email`, `specialite`, `mot_de_passe` et
renvoie `201` avec `{message, utilisateur}` : le message est « Votre demande a été transmise au comité des
risques. » et l'utilisateur est `expert`, `en_attente`, sans matricule. Le compte et une notification
`compte_expert.demande` par membre **actif** du comité sont écrits dans la même transaction. La connexion
reste refusée (`compte_en_attente`) tant que la demande n'est pas acceptée.

Routes réservées au comité (`comite_requis`, voir `app/comptes/dependances.py`) :

| Route | Succès | Erreurs |
|---|---|---|
| `GET /comptes-experts` | `200` : demandes en attente, la plus ancienne d'abord (`id`, `email`, `prenom`, `nom`, `specialite`, `cree_le`) | 401 `non_authentifie`, `jeton_invalide`, `jeton_expire` ; 403 `acces_refuse` |
| `POST /comptes-experts/{id}/accepter` | `200` : l'utilisateur, désormais `actif` ; e-mail « Votre compte est activé » | 404 `demande_introuvable` ; 409 `demande_deja_traitee` ; 401, 403 comme ci-dessus |
| `POST /comptes-experts/{id}/refuser` | `200` : la demande refusée ; e-mail de refus ; corps facultatif `{"motif": "..."}` (500 caractères au plus) repris dans l'e-mail | 404 `demande_introuvable` (aussi après un refus : le compte n'existe plus) ; 409 `demande_deja_traitee` (déjà accepté) ; 401, 403 |

Un refus **supprime** la ligne « en attente » : le compte n'est pas créé [CDC] et l'expert peut refaire une
demande avec la même adresse. Une décision marque comme lues les notifications de la demande. Le journal
d'audit reçoit `compte.valide` ou `compte.refuse` (acteur : le membre du comité ; `details` : spécialité, et
motif pour un refus), sans nom ni adresse de l'expert.

L'e-mail part **après** l'enregistrement de la décision. Si le serveur SMTP est en panne, la décision reste
valable et l'échec est écrit dans les logs (`bni.courriel`). La lecture des notifications par l'interface
n'a pas encore de route : elle viendra avec le branchement de l'interface (carte 4.2).

## 2. Tables de la plateforme (migrations 010 et suivantes)

Aucune table n'est créée hors migration (règle de `contrats.md`). `journal_audit` : migration 010 (carte
1.3). `matricules_autorises`, `utilisateurs` et `notifications` : migration 011 (carte 1.2).

- `matricules_autorises` : `matricule` (PK), `comite` (booléen). Importée depuis les 2 listes
  fournies par Amen Invest [CDC §8.2] ; le comité figure aussi dans la liste des employés.
- `utilisateurs` : `id` (UUID), `email` (unique, en minuscules), `mot_de_passe_hash`, `prenom`, `nom`,
  `role`, `specialite` (nulle sauf expert), `matricule` (unique, nul pour un expert, FK vers
  `matricules_autorises`), `statut`, `cree_le`. Les contraintes de la base reprennent celles de
  `UtilisateurCourant` : un expert a une spécialité et pas de matricule, un employé l'inverse, et seul un
  expert peut être `en_attente`.
- `notifications` : `id`, `destinataire_id` (FK vers `utilisateurs`, supprimée avec le compte), `type`
  (`domaine.verbe` comme les actions d'audit, ex. `compte_expert.demande`), `message`, `objet_type`,
  `objet_id`, `lue`, `cree_le`. Une demande de compte expert crée une ligne par membre actif du comité ;
  le workflow de validation (carte 4.2) réutilise la même table.
- `journal_audit` : voir §3.
- `demandes_validation` : un enregistrement par `DemandeValidation` (§4).
- `reponses` : `id`, `question`, `langue`, `utilisateur_id`, `texte`, `score` (0 à 1),
  `categorie` (1, 2 ou 3), `etat` (`confirmee` pour la catégorie 1, sinon un `EtatValidation`),
  `expert_id`, `raisonnement`, `domaine`, `contexte_personne` (physique ou morale),
  `contexte_residence` (résident ou non), `valide_par`, `valide_le`, `cree_le`. Les champs du cas
  capitalisé suivent [CDC §5.4 point 4].
- `reponse_sources` : `reponse_id`, `passage_id`, `document_id`, `version` du passage cité,
  `extrait`, `statut_juridique` **au moment de la réponse** [CDC §5.4 : « textes cités avec leur
  version »].

## 3. Journal d'audit [CDC §8.3.2 et §8.4.7]

- **Ajout seul** : jamais de `UPDATE` ni de `DELETE`. En base : droits `INSERT, SELECT`
  seulement pour le rôle applicatif, plus un déclencheur qui refuse `UPDATE`/`DELETE` (carte 1.3).
  Côté code, `ServiceAudit` n'a que `enregistrer(entree) -> int` et `lister(...)`.
- **Entrée** (`EntreeAudit`) : `horodatage` (UTC), `acteur_id` (nul pour le système), `acteur_role`,
  `action`, `objet_type`, `objet_id`, `details` (objet libre).
- **Nom d'action** : `domaine.verbe` en minuscules, par exemple `compte.cree`, `compte.valide`,
  `compte.refuse`, `connexion.reussie`, `document.depose`, `document.valide`, `validation.soumise`,
  `reponse.validee`, `agent.execution`, `verification.resultat`, `llm.appel`.
- **Qui écrit quoi** : la piste Yassmine écrit `document.*` (dépôt, veille, ingestion) ; la piste
  Chayma écrit le reste. Chaque appelant passe un `ServiceAudit` (le bouchon en attendant 1.3).
- Aucune donnée client ni secret dans `details`. Seuls des textes officiels publics et les questions
  transitent vers l'API externe [CLAUDE.md règle 8].

## 4. Workflow de validation

Un seul mécanisme pour deux objets : une `DemandeValidation` (`id` `V0001`, `type_objet`,
`objet_id`, `demandeur_id`, `expert_id`, `etat`, `resume`, `motif_refus`, dates).

| `type_objet` | Qui soumet | Parcours | État initial |
|---|---|---|---|
| `document` (dépôt ou veille, CDC §5.5) | Comité, ou le système (`demandeur` absent) | Comité → validé ou refusé | `en_attente_comite` |
| `reponse` de catégorie 2 ou 3 (CDC §5.4) | Collaborateur, qui choisit l'expert | Expert → comité → validé ou refusé | `en_attente_expert` |

États (`EtatValidation`) : `brouillon`, `en_attente_expert`, `en_attente_comite`, `validee`,
`refusee`. Une réponse de catégorie 1 n'entre pas dans le workflow (état `confirmee`).

**`ServiceWorkflow.soumettre(type_objet, objet_id, demandeur, *, expert_id, resume)`**, la seule
méthode que la piste Yassmine appelle (après ingestion d'un document, ou quand la veille détecte un
changement) :

- document : `expert_id` doit être absent, sinon `SoumissionInvalide` ;
- réponse : `demandeur` collaborateur et `expert_id` obligatoires ;
- une seule demande ouverte (`brouillon`, `en_attente_*`) par objet, sinon `SoumissionInvalide` ;
- écrit `validation.soumise` dans le journal d'audit ;
- renvoie la `DemandeValidation` créée ; `lire(demande_id)` la relit.

Les transitions suivantes (réponse de l'expert, décision du comité, notifications) sont internes à la
piste Chayma et ne font pas partie du contrat partagé. À la validation d'un document par le comité,
la piste Chayma appelle l'interface de publication de Yassmine (`statut_publication = publie`,
indexation, mise à jour du graphe). Cette interface est à définir dans `contrats.md`.

## 5. Messages WebSocket des questions

Route : `GET /api/v1/ws/questions?jeton=<JWT>` (WebSocket) [Décision : le navigateur ne peut pas poser
d'en-tête `Authorization` sur un WebSocket]. Tout compte actif peut l'utiliser. Le jeton est celui de
`POST /auth/connexion`, relu en base comme pour l'API.

**Refus de connexion** : le serveur accepte la connexion, envoie un message `erreur` (`code` =
`non_authentifie`, `jeton_invalide` ou `jeton_expire`, comme pour l'API) puis la ferme avec le code
**4401**. L'interface lit ainsi la raison, ce qu'un refus de poignée de main (403) ne permet pas.

**Journaux** : le jeton figure dans l'URL, donc dans les journaux d'uvicorn. Le backend le remplace par
`jeton=***` avant l'écriture (`backend/app/journalisation.py`). Si un proxy placé devant l'API (nginx, par
exemple) écrit lui aussi l'URL, il faudra y masquer le paramètre `jeton`.

**Échanges** : l'interface envoie une `QuestionRequete` (contrat d'API) en JSON texte, et peut en envoyer
plusieurs sur la même connexion. Un message qui n'est pas une `QuestionRequete` valide reçoit
`erreur` (`question_invalide`) sans fermer la connexion. Le serveur répond par des messages JSON avec un
champ `type` (`messages_ws.py`). Tant que le moteur (Phase 2) n'est pas branché, la réponse est factice
(aucune source, score 0, catégorie 3) mais respecte l'ordre ci-dessous.

| `type` | Contenu | Quand |
|---|---|---|
| `etape` | `etape` (`classification`, `recherche`, `analyse`, `verification`, `redaction`), `libelle` | Plusieurs fois, au fil du traitement |
| `sources` | `sources[]` : `document_id`, `passage_id`, `reference`, `extrait`, `statut_juridique`, `version` | Une fois, avant le texte |
| `texte` | `delta` : fragment à concaténer | Plusieurs fois |
| `score` | `score` (0 à 1), `categorie` (1, 2, 3), `necessite_validation`, `regles_appliquees` (`texte_abroge_cite`, `aucune_source`, `sujet_sensible`) | Une fois, après le texte |
| `fin` | `reponse_id`, `langue` | Dernier message |
| `erreur` | `code`, `message` | À la place de la suite ; termine le flux |

Règles du score [CDC §5.3] : catégorie 1 si score ≥ 0,80, catégorie 2 de 0,50 à 0,80, catégorie 3 sous
0,50 ; `aucune_source` force la catégorie 3 ; `texte_abroge_cite` et `sujet_sensible` forcent au
moins la catégorie 2.

## 6. Bouchons pour la piste Yassmine

```python
from contracts.stubs import AuditEnMemoire, WorkflowEnMemoire, utilisateur_factice
from contracts.plateforme import Role, TypeObjet

audit = AuditEnMemoire()
workflow = WorkflowEnMemoire(audit)
comite = utilisateur_factice(Role.COMITE_RISQUES)
demande = workflow.soumettre(TypeObjet.DOCUMENT, "D0123", comite, resume="Dépôt d'un texte")
```

Le jour de l'intégration, on remplace ces trois objets par les vrais services sans changer
l'appelant. Test de conformité : `ai-service/tests/test_contrats_plateforme.py`.

## 7. À trancher en relecture

1. **Ordre du circuit de validation.** Le CDC (§5.4) place l'expert avant le comité. Les maquettes de
   l'interface font l'inverse (le comité approuve la demande, puis un expert est assigné). Ce
   document suit le CDC : à confirmer avec Amen Invest.
2. **`soumettre` générique** (document et réponse) : c'est l'interprétation retenue pour la carte 1.1.
   Si Yassmine n'en a besoin que pour les documents, on garde la même signature.
3. **Jeton** : HS256, 8 h, sans rafraîchissement, jeton WebSocket dans l'URL. Le masquage dans les
   journaux d'uvicorn est fait (carte 1.2) ; reste à le faire dans un éventuel proxy en production.
4. **Emplacement du dossier des contrats** : **réglé (carte 1.2)**. Les contrats restent dans
   `ai-service/contracts/` (source unique). Le backend les utilise, ainsi que le journal d'audit
   (`ai-service/plateforme/`), sans les copier à la main : `docker-compose.yml` déclare deux contextes de
   build nommés (`additional_contexts`) que `backend/Dockerfile` copie dans `/code/contracts` et
   `/code/plateforme`, et `backend/pyproject.toml` ajoute `../ai-service` au `pythonpath` des tests.
   La logique des comptes vit dans `backend/app/` ; seuls les types et `AuditPostgres` sont partagés.
5. **Statuts d'objets de l'interface** (`refuse` pour un compte, `en_attente_comite` d'une demande
   d'expertise) à aligner sur les états ci-dessus lors du branchement de l'interface.

## 8. Règles d'équipe (carte 1.0)

- Chacune ne modifie que ses modules : Yassmine `ai-service/ingestion`, `retrieval`, `graph` ;
  Chayma `backend/`, `ai-service/agents`, `frontend/`. Les fichiers communs (`contrats*.md`,
  `ai-service/contracts/`, migrations) passent par une PR relue par l'autre.
- Une branche par carte Trello (`p1-0-...`), PR relue avant fusion dans `main`, `main` toujours vert.
- Point quotidien de 15 minutes.
