"""statut inconnu

Revision ID: 002
Revises: 001
"""
from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Un texte dont on ne connaît pas le statut ne doit pas passer pour « en vigueur »
    op.execute("ALTER TYPE statut_document ADD VALUE IF NOT EXISTS 'inconnu'")
    op.execute("ALTER TABLE documents ALTER COLUMN statut DROP DEFAULT")


def downgrade() -> None:
    # La valeur 'inconnu' ne peut pas être retirée d'un ENUM PostgreSQL : elle reste.
    op.execute("ALTER TABLE documents ALTER COLUMN statut SET DEFAULT 'en_vigueur'")