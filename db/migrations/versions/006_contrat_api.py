"""Alignement de la base sur le contrat d'API v1.

- sépare le statut juridique du statut de publication ;
- ajoute la date partielle (date_texte) à côté de date_publication ;
- ajoute les champs du contrat manquants (nature, nom_stable, pages, scanne...) ;
- ajoute hierarchie et langue aux passages.

Revision ID: 006
Revises: 005
"""
from alembic import op

revision = "006"
down_revision = "005"
branch_labels = None
depends_on = None

REGEX_ID = r"^D[0-9]{4}$"
REGEX_DATE = r"^[0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?$"

UPGRADE = [
    # 1. Le champ « statut » actuel est le statut juridique : on le renomme.
    "ALTER TABLE documents RENAME COLUMN statut TO statut_juridique",
    "ALTER INDEX idx_documents_statut RENAME TO idx_documents_statut_juridique",
    # 2. Statut de publication (nouveau).
    "CREATE TYPE statut_publication AS ENUM ('en_attente', 'publie')",
    "ALTER TABLE documents ADD COLUMN statut_publication statut_publication "
    "NOT NULL DEFAULT 'en_attente'",
    "CREATE INDEX idx_documents_statut_publication ON documents (statut_publication)",
    # 3. Date partielle : 2016, 2016-09 ou 2016-09-30.
    "ALTER TABLE documents ADD COLUMN date_texte text",
    "UPDATE documents SET date_texte = to_char(date_publication, 'YYYY-MM-DD') "
    "WHERE date_publication IS NOT NULL",
    f"ALTER TABLE documents ADD CONSTRAINT documents_date_texte_check "
    f"CHECK (date_texte IS NULL OR date_texte ~ '{REGEX_DATE}')",
    # 4. Champs du contrat qui manquaient.
    "ALTER TABLE documents ADD COLUMN nature text",
    "ALTER TABLE documents ADD CONSTRAINT documents_nature_check "
    "CHECK (nature IS NULL OR nature IN ('normatif', 'non normatif'))",
    "ALTER TABLE documents ADD COLUMN nom_stable text",
    "ALTER TABLE documents ADD CONSTRAINT documents_nom_stable_key UNIQUE (nom_stable)",
    "ALTER TABLE documents ADD COLUMN pages integer",
    "ALTER TABLE documents ADD CONSTRAINT documents_pages_check "
    "CHECK (pages IS NULL OR pages >= 1)",
    "ALTER TABLE documents ADD COLUMN scanne boolean NOT NULL DEFAULT false",
    "ALTER TABLE documents ADD COLUMN taille_ko integer",
    "ALTER TABLE documents ADD COLUMN date_collecte text",
    f"ALTER TABLE documents ADD CONSTRAINT documents_date_collecte_check "
    f"CHECK (date_collecte IS NULL OR date_collecte ~ '{REGEX_DATE}')",
    "ALTER TABLE documents ADD COLUMN remarques text",
    "ALTER TABLE documents ADD COLUMN doublon_de text REFERENCES documents (id)",
    "ALTER TABLE documents ADD COLUMN updated_at timestamptz NOT NULL DEFAULT now()",
    # 5. Format des identifiants (NOT VALID : n'échoue pas sur d'éventuelles anciennes lignes).
    f"ALTER TABLE documents ADD CONSTRAINT documents_id_format_check "
    f"CHECK (id ~ '{REGEX_ID}') NOT VALID",
    # 6. Passages : hiérarchie (Titre / Chapitre...) et langue.
    "ALTER TABLE passages ADD COLUMN hierarchie text[] NOT NULL DEFAULT '{}'",
    "ALTER TABLE passages ADD COLUMN langue langue_document",
]

DOWNGRADE = [
    "ALTER TABLE passages DROP COLUMN langue",
    "ALTER TABLE passages DROP COLUMN hierarchie",
    "ALTER TABLE documents DROP CONSTRAINT documents_id_format_check",
    "ALTER TABLE documents DROP COLUMN updated_at",
    "ALTER TABLE documents DROP COLUMN doublon_de",
    "ALTER TABLE documents DROP COLUMN remarques",
    "ALTER TABLE documents DROP COLUMN date_collecte",
    "ALTER TABLE documents DROP COLUMN taille_ko",
    "ALTER TABLE documents DROP COLUMN scanne",
    "ALTER TABLE documents DROP COLUMN pages",
    "ALTER TABLE documents DROP COLUMN nom_stable",
    "ALTER TABLE documents DROP COLUMN nature",
    "ALTER TABLE documents DROP COLUMN date_texte",
    "DROP INDEX idx_documents_statut_publication",
    "ALTER TABLE documents DROP COLUMN statut_publication",
    "DROP TYPE statut_publication",
    "ALTER INDEX idx_documents_statut_juridique RENAME TO idx_documents_statut",
    "ALTER TABLE documents RENAME COLUMN statut_juridique TO statut",
]


def upgrade() -> None:
    for sql in UPGRADE:
        op.execute(sql)


def downgrade() -> None:
    for sql in DOWNGRADE:
        op.execute(sql)