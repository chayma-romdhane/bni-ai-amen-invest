"""langue_document : ajoute 'fr/ar' pour les documents bilingues"""
from alembic import op

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TYPE langue_document ADD VALUE IF NOT EXISTS 'fr/ar'")


def downgrade():
    # Postgres ne permet pas de retirer une valeur d'un enum : rien à faire.
    pass