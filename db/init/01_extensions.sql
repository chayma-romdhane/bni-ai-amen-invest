-- Exécuté une seule fois, à la création du volume PostgreSQL.
CREATE EXTENSION IF NOT EXISTS vector;     -- pgvector (recherche sémantique)
CREATE EXTENSION IF NOT EXISTS pg_trgm;    -- similarité de texte (quasi-doublons)
-- Le schéma des tables est l'objet de la carte P0-1 : à concevoir à deux, puis ajouter ici (02_schema.sql).
