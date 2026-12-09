"""Schéma des comptes (migration 011) : les contraintes de la base reprennent celles des contrats.

Ces tests ont besoin d'une base PostgreSQL migrée (voir `conftest.py`). Chaque test s'exécute dans une
transaction annulée à la fin : aucune donnée ne reste.
"""
import pytest
from contracts.plateforme import Role, Specialite, StatutCompte
from psycopg import errors


def _matricule(conn, matricule="TEST-E001", comite=False):
    conn.execute(
        "INSERT INTO matricules_autorises (matricule, comite) VALUES (%s, %s)", (matricule, comite)
    )


def _utilisateur(conn, *, email="a@exemple.test", role="collaborateur", specialite=None,
                 matricule=None, statut="actif"):
    return conn.execute(
        "INSERT INTO utilisateurs (email, mot_de_passe_hash, prenom, nom, role, specialite, "
        "matricule, statut) VALUES (%s, 'hash-argon2', 'Prénom', 'Nom', %s, %s, %s, %s) RETURNING id",
        (email, role, specialite, matricule, statut),
    ).fetchone()[0]


def _refuse(conn, exception, **champs):
    """Vérifie que la base refuse l'insertion (la transaction du test reste utilisable)."""
    with pytest.raises(exception), conn.transaction():
        _utilisateur(conn, **champs)


def test_tables_creees(conn):
    for table in ("matricules_autorises", "utilisateurs", "notifications"):
        assert conn.execute("SELECT to_regclass(%s)", (table,)).fetchone()[0] is not None


def test_collaborateur_et_comite_ont_un_matricule(conn):
    _matricule(conn, "TEST-E001")
    _matricule(conn, "TEST-C001", comite=True)
    assert _utilisateur(conn, email="e@exemple.test", matricule="TEST-E001")
    assert _utilisateur(conn, email="c@exemple.test", role="comite_risques", matricule="TEST-C001")


def test_expert_a_une_specialite_et_pas_de_matricule(conn):
    assert _utilisateur(conn, role="expert", specialite="fiscale", statut="en_attente")


def test_expert_sans_specialite_refuse(conn):
    _refuse(conn, errors.CheckViolation, role="expert")


def test_expert_avec_matricule_refuse(conn):
    _matricule(conn)
    _refuse(conn, errors.CheckViolation, role="expert", specialite="juridique", matricule="TEST-E001")


def test_employe_sans_matricule_refuse(conn):
    _refuse(conn, errors.CheckViolation, role="collaborateur")


def test_employe_avec_specialite_refuse(conn):
    _matricule(conn)
    _refuse(conn, errors.CheckViolation, specialite="juridique", matricule="TEST-E001")


def test_seul_un_expert_peut_etre_en_attente(conn):
    _matricule(conn)
    _refuse(conn, errors.CheckViolation, matricule="TEST-E001", statut="en_attente")


def test_email_en_minuscules_obligatoire(conn):
    _matricule(conn)
    _refuse(conn, errors.CheckViolation, email="Majuscule@exemple.test", matricule="TEST-E001")


def test_email_unique(conn):
    _utilisateur(conn, role="expert", specialite="juridique", statut="en_attente")
    _refuse(conn, errors.UniqueViolation, role="expert", specialite="fiscale", statut="en_attente")


def test_matricule_doit_figurer_dans_la_liste(conn):
    _refuse(conn, errors.ForeignKeyViolation, matricule="INCONNU-1")


def test_un_seul_compte_par_matricule(conn):
    _matricule(conn)
    _utilisateur(conn, email="premier@exemple.test", matricule="TEST-E001")
    _refuse(conn, errors.UniqueViolation, email="second@exemple.test", matricule="TEST-E001")


def test_matricule_sans_espace_autour(conn):
    with pytest.raises(errors.CheckViolation), conn.transaction():
        _matricule(conn, " TEST-E001 ")


def test_valeurs_alignees_sur_les_contrats(conn):
    """Chaque valeur des énumérations des contrats est acceptée, une valeur inconnue est refusée."""
    _matricule(conn)
    assert _utilisateur(conn, email="r1@exemple.test", role=Role.COLLABORATEUR.value,
                        matricule="TEST-E001")
    for i, specialite in enumerate(Specialite):
        assert _utilisateur(conn, email=f"s{i}@exemple.test", role=Role.EXPERT.value,
                            specialite=specialite.value)
    for i, statut in enumerate(StatutCompte):
        assert _utilisateur(conn, email=f"t{i}@exemple.test", role=Role.EXPERT.value,
                            specialite="fiscale", statut=statut.value)
    _refuse(conn, errors.CheckViolation, email="x@exemple.test", role="administrateur",
            matricule="TEST-E001")


def test_notifications_supprimees_avec_le_compte(conn):
    utilisateur_id = _utilisateur(conn, role="expert", specialite="juridique", statut="en_attente")
    conn.execute(
        "INSERT INTO notifications (destinataire_id, type, message) VALUES (%s, %s, %s)",
        (utilisateur_id, "compte_expert.demande", "Nouvelle demande de compte expert"),
    )
    conn.execute("DELETE FROM utilisateurs WHERE id = %s", (utilisateur_id,))
    restantes = conn.execute(
        "SELECT count(*) FROM notifications WHERE destinataire_id = %s", (utilisateur_id,)
    ).fetchone()[0]
    assert restantes == 0


def test_notification_type_au_format_domaine_verbe(conn):
    utilisateur_id = _utilisateur(conn, role="expert", specialite="juridique", statut="en_attente")
    with pytest.raises(errors.CheckViolation), conn.transaction():
        conn.execute(
            "INSERT INTO notifications (destinataire_id, type, message) VALUES (%s, %s, %s)",
            (utilisateur_id, "Mauvais Format", "x"),
        )