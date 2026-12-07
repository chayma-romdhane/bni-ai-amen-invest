# Migrations du schéma (Alembic)

Ce dossier accueillera les migrations Alembic du schéma relationnel (carte P0-1).
Alembic n'est pas encore installé : il sera ajouté avec le premier schéma.

À ne pas confondre avec `db/init/`, exécuté **une seule fois** par PostgreSQL à la création du volume
(extensions `vector` et `pg_trgm`). Les tables, elles, passeront toutes par des migrations.

Rappel : la table d'audit n'accepte ni UPDATE ni DELETE (règle 6 du CLAUDE.md).
