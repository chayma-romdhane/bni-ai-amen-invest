"""Comptes, listes de matricules et notifications

- matricules_autorises : liste des employés autorisés à s'inscrire. `comite` vaut vrai pour
  les membres du comité des risques, qui figurent aussi dans la liste des employés.
- utilisateurs : un compte par personne. Les contraintes reprennent `UtilisateurCourant`
  (ai-service/contracts/plateforme.py) : un expert a une spécialité et pas de matricule, un employé a
  un matricule et pas de spécialité. Seul un expert peut être « en_attente ». L'e-mail est stocké en
  minuscules, sans espace autour : l'unicité est donc insensible à la casse.
- notifications : messages destinés à un utilisateur (demande de compte expert pour le comité, puis
  les notifications du workflow de validation). Supprimées avec le compte.

Le mot de passe n'est jamais stocké en clair : `mot_de_passe_hash` contient un hachage Argon2.

"""
from alembic import op

revision = "011"
down_revision = "010"
branch_labels = None
depends_on = None

ROLES = ("collaborateur", "expert", "comite_risques")
SPECIALITES = ("juridique", "fiscale")
STATUTS = ("actif", "en_attente", "inactif")


def _liste(valeurs: tuple[str, ...]) -> str:
    return ", ".join(f"'{v}'" for v in valeurs)


def upgrade() -> None:
    op.execute("""
        CREATE TABLE matricules_autorises (
            matricule TEXT PRIMARY KEY CHECK (matricule <> '' AND matricule = btrim(matricule)),
            comite    BOOLEAN NOT NULL DEFAULT false
        )""")

    op.execute(f"""
        CREATE TABLE utilisateurs (
            id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            email             TEXT NOT NULL UNIQUE
                              CHECK (email <> '' AND email = lower(btrim(email))),
            mot_de_passe_hash TEXT NOT NULL CHECK (mot_de_passe_hash <> ''),
            prenom            TEXT NOT NULL CHECK (prenom <> ''),
            nom               TEXT NOT NULL CHECK (nom <> ''),
            role              TEXT NOT NULL CHECK (role IN ({_liste(ROLES)})),
            specialite        TEXT CHECK (specialite IN ({_liste(SPECIALITES)})),
            matricule         TEXT UNIQUE REFERENCES matricules_autorises (matricule),
            statut            TEXT NOT NULL DEFAULT 'actif' CHECK (statut IN ({_liste(STATUTS)})),
            cree_le           TIMESTAMPTZ NOT NULL DEFAULT now(),
            CONSTRAINT utilisateurs_coherence_role CHECK (
                (role = 'expert' AND specialite IS NOT NULL AND matricule IS NULL)
                OR (role <> 'expert' AND specialite IS NULL AND matricule IS NOT NULL)
            ),
            CONSTRAINT utilisateurs_attente_expert CHECK (statut <> 'en_attente' OR role = 'expert')
        )""")
    op.execute("CREATE INDEX idx_utilisateurs_role_statut ON utilisateurs (role, statut)")

    op.execute("""
        CREATE TABLE notifications (
            id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            destinataire_id UUID NOT NULL REFERENCES utilisateurs (id) ON DELETE CASCADE,
            type            TEXT NOT NULL CHECK (type ~ '^[a-z_]+\\.[a-z_]+$'),
            message         TEXT NOT NULL CHECK (message <> ''),
            objet_type      TEXT,
            objet_id        TEXT,
            lue             BOOLEAN NOT NULL DEFAULT false,
            cree_le         TIMESTAMPTZ NOT NULL DEFAULT now()
        )""")
    op.execute(
        "CREATE INDEX idx_notifications_destinataire "
        "ON notifications (destinataire_id, lue, cree_le DESC)"
    )


def downgrade() -> None:
    op.execute("DROP TABLE notifications")
    op.execute("DROP TABLE utilisateurs")
    op.execute("DROP TABLE matricules_autorises")