"""documents et passages

Revision ID: 001
Revises:
"""
from alembic import op

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE TYPE statut_document AS ENUM ('en_vigueur', 'modifie', 'abroge')")
    op.execute("CREATE TYPE langue_document AS ENUM ('fr', 'ar')")
    op.execute("""
        CREATE TABLE documents (
            id               TEXT PRIMARY KEY,
            titre            TEXT NOT NULL,
            numero           TEXT,
            date_publication DATE,
            autorite         TEXT,
            domaine          TEXT NOT NULL,
            langue           langue_document NOT NULL,
            statut           statut_document NOT NULL DEFAULT 'en_vigueur',
            url_origine      TEXT,
            sha256           CHAR(64) NOT NULL UNIQUE,
            chemin_fichier   TEXT NOT NULL,
            created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE passages (
            id          TEXT PRIMARY KEY,
            document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            ordre       INT  NOT NULL,
            page        INT,
            article     TEXT,
            texte       TEXT NOT NULL,
            UNIQUE (document_id, ordre)
        )
    """)
    op.execute("CREATE INDEX idx_passages_document ON passages (document_id)") #Retrouver rapidement tous les passages d'un document
    op.execute("CREATE INDEX idx_documents_domaine ON documents (domaine)") #Filtrer les documents par domaine
    op.execute("CREATE INDEX idx_documents_statut ON documents (statut)") #Filtrer les documents par statut


def downgrade() -> None:
    op.execute("DROP TABLE passages")
    op.execute("DROP TABLE documents")
    op.execute("DROP TYPE langue_document")
    op.execute("DROP TYPE statut_document")