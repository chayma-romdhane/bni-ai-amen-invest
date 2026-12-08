"""Journal d'audit en ajout seul (carte 1.3, docs/contrats-plateforme.md §3).

- journal_audit : une ligne par action (compte, connexion, document, validation, agent, appel LLM).
  Les colonnes suivent `EntreeAudit` (ai-service/contracts/plateforme.py). Les données propres à
  chaque action (question, sources, score, catégorie, validateur, modèle, coût…) vont dans `details`.
- Non modifiable : un déclencheur refuse tout UPDATE, DELETE et TRUNCATE, quel que soit le rôle
  qui se connecte (règle 6 du CLAUDE.md). Le numéro `id` est croissant et jamais réutilisé.

Revision ID: 010
Revises: 009
"""
from alembic import op

revision = "010"
down_revision = "009"
branch_labels = None
depends_on = None

ROLES = ("collaborateur", "expert", "comite_risques")


def upgrade() -> None:
    roles = ", ".join(f"'{r}'" for r in ROLES)
    op.execute(f"""
        CREATE TABLE journal_audit (
            id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            horodatage  TIMESTAMPTZ NOT NULL DEFAULT now(),
            acteur_id   TEXT,
            acteur_role TEXT CHECK (acteur_role IN ({roles})),
            action      TEXT NOT NULL CHECK (action ~ '^[a-z_]+\\.[a-z_]+$'),
            objet_type  TEXT,
            objet_id    TEXT,
            details     JSONB NOT NULL DEFAULT '{{}}'::jsonb,
            CHECK (jsonb_typeof(details) = 'object')
        )""")
    op.execute("CREATE INDEX idx_audit_horodatage ON journal_audit (horodatage DESC)")
    op.execute("CREATE INDEX idx_audit_acteur ON journal_audit (acteur_id, horodatage DESC)")
    op.execute("CREATE INDEX idx_audit_action ON journal_audit (action, horodatage DESC)")
    op.execute("CREATE INDEX idx_audit_objet ON journal_audit (objet_type, objet_id)")

    op.execute("""
        CREATE FUNCTION journal_audit_refuser_modification() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'journal_audit est en ajout seul : % interdit', TG_OP
                USING ERRCODE = 'insufficient_privilege';
        END;
        $$""")
    op.execute("""
        CREATE TRIGGER journal_audit_pas_de_modification
        BEFORE UPDATE OR DELETE ON journal_audit
        FOR EACH ROW EXECUTE FUNCTION journal_audit_refuser_modification()""")
    op.execute("""
        CREATE TRIGGER journal_audit_pas_de_vidage
        BEFORE TRUNCATE ON journal_audit
        FOR EACH STATEMENT EXECUTE FUNCTION journal_audit_refuser_modification()""")


def downgrade() -> None:
    # DROP TABLE n'est pas bloqué par les déclencheurs : réservé au retour arrière en développement.
    op.execute("DROP TABLE journal_audit")
    op.execute("DROP FUNCTION journal_audit_refuser_modification()")
