from alembic import op

revision = "005"
down_revision = "004"
branch_labels = None
depends_on = None

TYPES = ("modifie", "abroge", "remplace", "applique", "renvoie_a", "exception_de", "cite", "concerne", "traduction_de")


def upgrade():
    op.execute("CREATE TYPE type_relation AS ENUM (" + ", ".join(f"'{t}'" for t in TYPES) + ")")
    op.execute("""
        CREATE TABLE relations (
            id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            source_id     TEXT REFERENCES documents (id) ON DELETE RESTRICT,
            source_citee  TEXT,
            cible_id      TEXT REFERENCES documents (id) ON DELETE RESTRICT,
            cible_citee   TEXT,
            type          type_relation NOT NULL,
            portee        TEXT CHECK (portee IN ('totale', 'partielle')),
            articles      TEXT,
            confiance     TEXT NOT NULL CHECK (confiance IN ('haute', 'moyenne', 'faible')),
            origine       TEXT NOT NULL CHECK (origine IN ('texte', 'ocr', 'nom_de_fichier', 'manuel')),
            extrait       TEXT,
            pages         TEXT,
            validee       BOOLEAN NOT NULL DEFAULT FALSE,
            validee_par   TEXT,
            validee_le    TIMESTAMPTZ,
            cree_le       TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (source_id IS NOT NULL OR source_citee IS NOT NULL),
            CHECK (cible_id  IS NOT NULL OR cible_citee  IS NOT NULL),
            CHECK (source_id IS NULL OR cible_id IS NULL OR source_id <> cible_id),
            CHECK (portee IS NULL OR type = 'abroge'),
            CHECK (NOT validee OR validee_le IS NOT NULL)
        )""")
    # une même relation (mêmes extrémités, même type, mêmes articles) n'existe qu'une fois
    op.execute("""
        CREATE UNIQUE INDEX ux_relations ON relations (
            COALESCE(source_id, source_citee), COALESCE(cible_id, cible_citee), type, COALESCE(articles, ''))""")
    op.execute("CREATE INDEX ix_relations_cible ON relations (cible_id, type) WHERE validee")
    op.execute("CREATE INDEX ix_relations_source ON relations (source_id, type) WHERE validee")


def downgrade():
    op.execute("DROP TABLE IF EXISTS relations")
    op.execute("DROP TYPE IF EXISTS type_relation")
