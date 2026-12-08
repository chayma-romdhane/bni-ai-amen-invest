"""Graphe et documents en attente (contrats P1-0, docs/contrats-graphe-en-attente.md).

- relations.date_effet : date d'effet d'une relation (modifie, abroge, remplace) ; copiée sur l'arête
  Neo4j par la synchronisation (carte 2.3) pour calculer les versions des articles.
- passages.article_cle : clé normalisée de l'article (« 12 », « 12-bis »), identique en français et
  en arabe ; remplie par l'ingestion. Reste vide tant que l'ingestion ne la calcule pas.
- statut_publication : ajoute « refuse » (document refusé par le comité des risques).
- documents_en_attente : fiche d'analyse produite par l'ingestion (dépôt ou veille) et lue par le
  comité. Elle ne modifie rien dans la base ni dans le graphe : seule la validation du comité le fait.
  La fiche est conservée après la décision (traçabilité).

Revision ID: 009
Revises: 008
"""
from alembic import op

revision = "009"
down_revision = "008"
branch_labels = None
depends_on = None

CLASSEMENTS = ("nouveau_texte", "nouvelle_version", "texte_modificatif", "texte_abrogatif")
ETATS = ("detecte", "en_analyse", "pret_pour_validation", "echec")
ORIGINES = ("depot", "veille")


def _liste(valeurs: tuple[str, ...]) -> str:
    return ", ".join(f"'{v}'" for v in valeurs)


def upgrade() -> None:
    op.execute("ALTER TABLE relations ADD COLUMN date_effet date")

    op.execute("ALTER TABLE passages ADD COLUMN article_cle text")
    op.execute(
        "CREATE INDEX idx_passages_article_cle ON passages (document_id, article_cle) "
        "WHERE article_cle IS NOT NULL"
    )

    # La nouvelle valeur ne doit pas être utilisée dans cette même transaction.
    op.execute("ALTER TYPE statut_publication ADD VALUE IF NOT EXISTS 'refuse'")

    op.execute(f"""
        CREATE TABLE documents_en_attente (
            document_id         TEXT PRIMARY KEY REFERENCES documents (id) ON DELETE RESTRICT,
            origine             TEXT NOT NULL CHECK (origine IN ({_liste(ORIGINES)})),
            etat                TEXT NOT NULL CHECK (etat IN ({_liste(ETATS)})),
            classement          TEXT CHECK (classement IN ({_liste(CLASSEMENTS)})),
            texte_rattache_id   TEXT REFERENCES documents (id) ON DELETE RESTRICT,
            date_effet          DATE,
            source_url          TEXT,
            reference           JSONB NOT NULL,
            doublon             JSONB,
            articles_touches    JSONB NOT NULL DEFAULT '[]'::jsonb,
            relations_proposees JSONB NOT NULL DEFAULT '[]'::jsonb,
            resume              TEXT NOT NULL DEFAULT '',
            erreur              TEXT,
            detecte_le          TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (jsonb_typeof(reference) = 'object'),
            CHECK (jsonb_typeof(articles_touches) = 'array'),
            CHECK (jsonb_typeof(relations_proposees) = 'array'),
            CHECK (etat <> 'pret_pour_validation' OR classement IS NOT NULL),
            CHECK (classement IS NULL OR classement = 'nouveau_texte'
                   OR texte_rattache_id IS NOT NULL),
            CHECK (texte_rattache_id IS NULL OR texte_rattache_id <> document_id),
            CHECK (etat <> 'echec' OR erreur IS NOT NULL)
        )""")
    # Liste du comité : documents prêts, du plus récent au plus ancien.
    op.execute("CREATE INDEX idx_en_attente_etat ON documents_en_attente (etat, detecte_le DESC)")
    op.execute("CREATE INDEX idx_en_attente_origine ON documents_en_attente (origine)")


def downgrade() -> None:
    op.execute("DROP TABLE documents_en_attente")
    op.execute("DROP INDEX idx_passages_article_cle")
    op.execute("ALTER TABLE passages DROP COLUMN article_cle")
    op.execute("ALTER TABLE relations DROP COLUMN date_effet")
    # La valeur 'refuse' ne peut pas être retirée d'un ENUM PostgreSQL : elle reste (comme en 002).
