"""Version et période d'effet des passages (copie synchronisée depuis le graphe Neo4j).

Le graphe est la source de vérité ; ces colonnes sont mises à jour par la synchronisation
(carte 2.3) pour que la recherche filtre par date sans interroger Neo4j.
Un passage est applicable à la date d si : date_debut_effet <= d
et (date_fin_effet IS NULL OR date_fin_effet > d).

Revision ID: 008
Revises: 007
"""
from alembic import op

revision = "008"
down_revision = "007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE passages ADD COLUMN version integer NOT NULL DEFAULT 1")
    op.execute("ALTER TABLE passages ADD COLUMN date_debut_effet date")
    op.execute("ALTER TABLE passages ADD COLUMN date_fin_effet date")
    op.execute("ALTER TABLE passages ADD COLUMN statut_juridique statut_document")
    op.execute("ALTER TABLE passages ADD COLUMN synchronise_le timestamptz")
    op.execute("CREATE INDEX idx_passages_effet ON passages (date_debut_effet, date_fin_effet)")


def downgrade() -> None:
    op.execute("DROP INDEX idx_passages_effet")
    op.execute("ALTER TABLE passages DROP COLUMN synchronise_le")
    op.execute("ALTER TABLE passages DROP COLUMN statut_juridique")
    op.execute("ALTER TABLE passages DROP COLUMN date_fin_effet")
    op.execute("ALTER TABLE passages DROP COLUMN date_debut_effet")
    op.execute("ALTER TABLE passages DROP COLUMN version")