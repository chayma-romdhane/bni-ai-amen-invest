"""documents.type : nature du texte (loi, décret, circulaire, décision générale…)

Texte libre (pas d'enum) : la liste des types n'est pas encore figée. Elle viendra de l'inventaire
(colonne `type`) ; on passera à un enum quand elle sera stable.

Revision ID: 004
Revises: 003
"""
from alembic import op

revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE documents ADD COLUMN IF NOT EXISTS type TEXT")
    op.execute("CREATE INDEX IF NOT EXISTS ix_documents_type ON documents (type)")


def downgrade():
    op.execute("DROP INDEX IF EXISTS ix_documents_type")
    op.execute("ALTER TABLE documents DROP COLUMN IF EXISTS type")