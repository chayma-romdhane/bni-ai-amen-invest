from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "bni"
    postgres_password: str = ""
    postgres_db: str = "bni"

    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = ""

    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = ""
    minio_secret_key: str = ""
    minio_bucket: str = "documents"

    redis_url: str = "redis://localhost:6379/0"
    opensearch_url: str = "http://localhost:9200"
    jwt_secret: str = ""
    jwt_duree_heures: int = 8
    smtp_host: str = ""
    smtp_port: int = 1025
    smtp_from: str = "noreply@bni-ai.local"


settings = Settings()
