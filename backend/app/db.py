"""Connexion à PostgreSQL pour les routes (dépendance FastAPI)."""
from collections.abc import Iterator

import psycopg

from app.config import settings as s


def connexion_base() -> Iterator[psycopg.Connection]:
    """Une connexion par requête, fermée à la fin.

    `autocommit=True` : chaque requête SQL est validée seule. Les écritures qui doivent former un
    tout sont regroupées dans `with conn.transaction():` (une vraie transaction, validée à la sortie
    du bloc). Les tests remplacent cette dépendance par une connexion dont la transaction est annulée.
    """
    conn = psycopg.connect(
        host=s.postgres_host, port=s.postgres_port, user=s.postgres_user,
        password=s.postgres_password, dbname=s.postgres_db, connect_timeout=5,
        autocommit=True,
    )
    try:
        yield conn
    finally:
        conn.close()