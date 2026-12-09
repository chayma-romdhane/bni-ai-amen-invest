"""Règles de gestion des comptes (CDC §8.2, règles R1 à R4) et de la connexion.

Aucune de ces fonctions ne valide de transaction elle-même, sauf l'écriture groupée de
`inscrire_employe` (`with conn.transaction()`). La connexion vient de `app.db.connexion_base`.
"""
import uuid

from contracts.plateforme import Role, StatutCompte, UtilisateurCourant
from psycopg import Connection, errors

from app.comptes import securite
from app.errors import ErreurMetier
from app.schemas.comptes import InscriptionEmploye

COLONNES = "id, email, prenom, nom, role, specialite, matricule, statut"


def _vers_utilisateur(ligne: tuple) -> UtilisateurCourant:
    return UtilisateurCourant(
        id=str(ligne[0]), email=ligne[1], prenom=ligne[2], nom=ligne[3], role=ligne[4],
        specialite=ligne[5], matricule=ligne[6], statut=ligne[7],
    )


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
        raise ErreurMetier(
            409, "email_deja_utilise", "Un compte existe déjà avec cette adresse e-mail."
        ) from None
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