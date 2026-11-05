"""Vérifie que chaque service de la stack répond. Sert de test d'environnement."""
import psycopg
from minio import Minio
from neo4j import GraphDatabase

from .config import settings as s


def check_postgres() -> str:
    with psycopg.connect(
        host=s.postgres_host, port=s.postgres_port, user=s.postgres_user,
        password=s.postgres_password, dbname=s.postgres_db, connect_timeout=3,
    ) as conn:
        row = conn.execute("SELECT 1 FROM pg_extension WHERE extname = 'vector'").fetchone()
    if row is None:
        raise RuntimeError("extension pgvector absente")
    return "ok (pgvector actif)"


def check_neo4j() -> str:
    with GraphDatabase.driver(s.neo4j_uri, auth=(s.neo4j_user, s.neo4j_password)) as driver:
        driver.verify_connectivity()
    return "ok"


def check_minio() -> str:
    client = Minio(s.minio_endpoint, access_key=s.minio_access_key,
                   secret_key=s.minio_secret_key, secure=False)
    if not client.bucket_exists(s.minio_bucket):
        raise RuntimeError(f"bucket '{s.minio_bucket}' absent")
    return "ok (bucket présent)"


def check_all() -> dict:
    results = {}
    for name, fn in (("postgres", check_postgres), ("neo4j", check_neo4j), ("minio", check_minio)):
        try:
            results[name] = fn()
        except Exception as exc:  # noqa: BLE001 - on veut afficher le message, quel qu'il soit
            results[name] = f"ERREUR : {exc}"
    return results
