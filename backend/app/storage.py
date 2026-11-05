"""Stockage des documents (API S3, compatible MinIO) : création du bucket au démarrage."""
import logging
import time

from minio import Minio
from minio.commonconfig import ENABLED
from minio.versioningconfig import VersioningConfig

from .config import settings as s

logger = logging.getLogger(__name__)


def get_client() -> Minio:
    return Minio(s.minio_endpoint, access_key=s.minio_access_key,
                 secret_key=s.minio_secret_key, secure=False)


def ensure_bucket(attempts: int = 10, delay: float = 2.0) -> bool:
    """Crée le bucket s'il manque et active le versionnement (exigence du cahier des charges).

    Le stockage peut mettre quelques secondes à démarrer : on réessaie plusieurs fois.
    Renvoie False si toutes les tentatives échouent, sans lever d'exception.
    """
    client = get_client()
    for attempt in range(1, attempts + 1):
        try:
            if not client.bucket_exists(s.minio_bucket):
                client.make_bucket(s.minio_bucket)
            client.set_bucket_versioning(s.minio_bucket, VersioningConfig(ENABLED))
            logger.info("bucket '%s' prêt (versionnement actif)", s.minio_bucket)
            return True
        except Exception as exc:  # noqa: BLE001 - toute erreur doit seulement donner lieu à un nouvel essai
            logger.warning("stockage indisponible (tentative %d/%d) : %s", attempt, attempts, exc)
            if attempt < attempts:
                time.sleep(delay)
    logger.warning("bucket '%s' non initialisé : l'API démarre sans stockage", s.minio_bucket)
    return False
