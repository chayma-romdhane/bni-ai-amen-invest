"""Règles de gestion des comptes et de la connexion.

Aucune de ces fonctions ne valide de transaction elle-même, sauf l'écriture groupée de
`inscrire_employe` (`with conn.transaction()`). La connexion vient de `app.db.connexion_base`.
"""
import uuid

from contracts.plateforme import Role, StatutCompte, UtilisateurCourant
from psycopg import Connection, errors

from app.comptes import securite
from app.errors import ErreurMetier
from app.schemas.comptes import DemandeCompteExpert, InscriptionEmploye, InscriptionExpert

COLONNES = "id, email, prenom, nom, role, specialite, matricule, statut"
COLONNES_DEMANDE = "id, email, prenom, nom, specialite, cree_le"
MESSAGE_DEMANDE_TRANSMISE = "Votre demande a été transmise au comité des risques."

def _vers_utilisateur(ligne: tuple) -> UtilisateurCourant:
    return UtilisateurCourant(
        id=str(ligne[0]), email=ligne[1], prenom=ligne[2], nom=ligne[3], role=ligne[4],
        specialite=ligne[5], matricule=ligne[6], statut=ligne[7],
    )

def _email_deja_utilise() -> ErreurMetier:
    return ErreurMetier(409, "email_deja_utilise", "Un compte existe déjà avec cette adresse e-mail.")

def trouver_par_id(conn: Connection, utilisateur_id: str) -> UtilisateurCourant | None:
    try:
        identifiant = uuid.UUID(utilisateur_id)
    except ValueError:
        return None
    ligne = conn.execute(
        f"SELECT {COLONNES} FROM utilisateurs WHERE id = %s", (identifiant,)
    ).fetchone()
    return _vers_utilisateur(ligne) if ligne else None


def inscrire_employe(conn: Connection, donnees: InscriptionEmploye) -> UtilisateurCourant:
    """R1 à R4 : le matricule doit figurer dans la liste ; le profil dépend de la liste du comité."""
    liste = conn.execute(
        "SELECT comite FROM matricules_autorises WHERE matricule = %s", (donnees.matricule,)
    ).fetchone()
    if liste is None:  # R1
        raise ErreurMetier(403, "matricule_non_reconnu", "Matricule non reconnu.")
    deja_associe = conn.execute(
        "SELECT 1 FROM utilisateurs WHERE matricule = %s", (donnees.matricule,)
    ).fetchone()
    if deja_associe:  # R2
        raise ErreurMetier(
            409, "compte_existant",
            "Compte existant : connectez-vous avec votre e-mail et votre mot de passe.",
            {"redirection": "connexion"},
        )
    role = Role.COMITE_RISQUES if liste[0] else Role.COLLABORATEUR  # R3 puis R4
    hachage = securite.hacher(donnees.mot_de_passe)
    try:
        with conn.transaction():
            ligne = conn.execute(
                "INSERT INTO utilisateurs (email, mot_de_passe_hash, prenom, nom, role, matricule) "
                f"VALUES (%s, %s, %s, %s, %s, %s) RETURNING {COLONNES}",
                (donnees.email, hachage, donnees.prenom, donnees.nom, role.value, donnees.matricule),
            ).fetchone()
    except errors.UniqueViolation as exc:
        # Deux demandes simultanées : la base tranche, avec les mêmes messages que ci-dessus.
        if exc.diag.constraint_name == "utilisateurs_matricule_key":
            raise ErreurMetier(
                409, "compte_existant",
                "Compte existant : connectez-vous avec votre e-mail et votre mot de passe.",
                {"redirection": "connexion"},
            ) from None
        raise _email_deja_utilise() from None
    return _vers_utilisateur(ligne)


def _identifiants_incorrects() -> ErreurMetier:
    return ErreurMetier(401, "identifiants_incorrects", "Identifiants incorrects.")


def authentifier(conn: Connection, email: str, mot_de_passe: str) -> UtilisateurCourant:
    """Vérifie l'e-mail et le mot de passe, puis le statut du compte.

    Le statut n'est révélé qu'avec le bon mot de passe : un inconnu ne peut pas savoir si une
    adresse correspond à une demande d'expert en attente.
    """
    ligne = conn.execute(
        f"SELECT {COLONNES}, mot_de_passe_hash FROM utilisateurs WHERE email = %s", (email,)
    ).fetchone()
    if ligne is None:
        securite.verifier_factice(mot_de_passe)
        raise _identifiants_incorrects()
    if not securite.verifier(mot_de_passe, ligne[-1]):
        raise _identifiants_incorrects()
    utilisateur = _vers_utilisateur(ligne[:-1])
    if utilisateur.statut is StatutCompte.EN_ATTENTE:  # R5
        raise ErreurMetier(
            403, "compte_en_attente",
            "Votre compte est en attente de validation du comité des risques.",
        )
    if utilisateur.statut is StatutCompte.INACTIF:
        raise ErreurMetier(403, "compte_inactif", "Ce compte n'est pas actif.")
    return utilisateur


# ---------------------------------------------------------------- Experts 


def inscrire_expert(conn: Connection, donnees: InscriptionExpert) -> UtilisateurCourant:
    """R5 : compte « en attente » sans matricule, et une notification pour chaque membre actif du comité.

    Le compte et les notifications sont écrits dans la même transaction : pas de demande sans
    notification, pas de notification sans demande.
    """
    hachage = securite.hacher(donnees.mot_de_passe)
    message = (
        f"Nouvelle demande de compte expert : {donnees.prenom} {donnees.nom} "
        f"({donnees.specialite.value})."
    )
    try:
        with conn.transaction():
            ligne = conn.execute(
                "INSERT INTO utilisateurs "
                "(email, mot_de_passe_hash, prenom, nom, role, specialite, statut) "
                f"VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING {COLONNES}",
                (donnees.email, hachage, donnees.prenom, donnees.nom, Role.EXPERT.value,
                 donnees.specialite.value, StatutCompte.EN_ATTENTE.value),
            ).fetchone()
            conn.execute(
                "INSERT INTO notifications (destinataire_id, type, message, objet_type, objet_id) "
                "SELECT id, 'compte_expert.demande', %s, 'compte', %s FROM utilisateurs "
                "WHERE role = %s AND statut = %s",
                (message, str(ligne[0]), Role.COMITE_RISQUES.value, StatutCompte.ACTIF.value),
            )
    except errors.UniqueViolation:
        raise _email_deja_utilise() from None
    return _vers_utilisateur(ligne)


def lister_demandes_experts(conn: Connection) -> list[DemandeCompteExpert]:
    """Les demandes d'experts en attente, la plus ancienne d'abord."""
    lignes = conn.execute(
        f"SELECT {COLONNES_DEMANDE} FROM utilisateurs WHERE role = %s AND statut = %s "
        "ORDER BY cree_le, id",
        (Role.EXPERT.value, StatutCompte.EN_ATTENTE.value),
    ).fetchall()
    return [_vers_demande(ligne) for ligne in lignes]


def _vers_demande(ligne: tuple) -> DemandeCompteExpert:
    return DemandeCompteExpert(
        id=str(ligne[0]), email=ligne[1], prenom=ligne[2], nom=ligne[3],
        specialite=ligne[4], cree_le=ligne[5],
    )


def _identifiant_demande(demande_id: str) -> uuid.UUID:
    try:
        return uuid.UUID(demande_id)
    except ValueError:
        raise ErreurMetier(404, "demande_introuvable", "Demande de compte introuvable.") from None


def _erreur_demande_non_traitable(conn: Connection, identifiant: uuid.UUID) -> ErreurMetier:
    """404 si l'identifiant ne désigne aucun expert, 409 si la demande est déjà traitée."""
    ligne = conn.execute(
        "SELECT 1 FROM utilisateurs WHERE id = %s AND role = %s",
        (identifiant, Role.EXPERT.value),
    ).fetchone()
    if ligne:
        return ErreurMetier(409, "demande_deja_traitee", "Cette demande a déjà été traitée.")
    return ErreurMetier(404, "demande_introuvable", "Demande de compte introuvable.")


def _marquer_notifications_lues(conn: Connection, demande_id: uuid.UUID) -> None:
    conn.execute(
        "UPDATE notifications SET lue = true WHERE type = 'compte_expert.demande' AND objet_id = %s",
        (str(demande_id),),
    )


def accepter_expert(conn: Connection, demande_id: str) -> UtilisateurCourant:
    """R6, acceptation : le compte devient actif. Une seule instruction décide : si deux membres du
    comité cliquent en même temps, un seul passe, l'autre reçoit « demande déjà traitée »."""
    identifiant = _identifiant_demande(demande_id)
    with conn.transaction():
        ligne = conn.execute(
            "UPDATE utilisateurs SET statut = %s WHERE id = %s AND role = %s AND statut = %s "
            f"RETURNING {COLONNES}",
            (StatutCompte.ACTIF.value, identifiant, Role.EXPERT.value,
             StatutCompte.EN_ATTENTE.value),
        ).fetchone()
        if ligne is None:
            raise _erreur_demande_non_traitable(conn, identifiant)
        _marquer_notifications_lues(conn, identifiant)
    return _vers_utilisateur(ligne)


def refuser_expert(conn: Connection, demande_id: str) -> DemandeCompteExpert:
    """R6, refus : le compte n'est pas créé, la ligne « en attente » est donc supprimée."""
    identifiant = _identifiant_demande(demande_id)
    with conn.transaction():
        ligne = conn.execute(
            "DELETE FROM utilisateurs WHERE id = %s AND role = %s AND statut = %s "
            f"RETURNING {COLONNES_DEMANDE}",
            (identifiant, Role.EXPERT.value, StatutCompte.EN_ATTENTE.value),
        ).fetchone()
        if ligne is None:
            raise _erreur_demande_non_traitable(conn, identifiant)
        _marquer_notifications_lues(conn, identifiant)
    return _vers_demande(ligne)