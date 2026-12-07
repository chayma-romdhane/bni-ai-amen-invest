"""Ajout du type de corpus (juridique, fiscal, fiscal et juridique) sur les documents.

Utilisé par les agents pour filtrer leur recherche :
  - agent juridique : type_corpus IN ('juridique', 'fiscal et juridique')
  - agent fiscal    : type_corpus IN ('fiscal', 'fiscal et juridique')
Valeurs calculées par scripts/classer_corpus.py (data/inventaire_corpus.csv).

Revision ID: 007
Revises: 006
"""
from alembic import op

revision = "007"
down_revision = "006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE TYPE type_corpus AS ENUM ('juridique', 'fiscal', 'fiscal et juridique')")
    op.execute("ALTER TABLE documents ADD COLUMN type_corpus type_corpus")
    op.execute("CREATE INDEX idx_documents_type_corpus ON documents (type_corpus)")


def downgrade() -> None:
    op.execute("DROP INDEX idx_documents_type_corpus")
    op.execute("ALTER TABLE documents DROP COLUMN type_corpus")
    op.execute("DROP TYPE type_corpus")