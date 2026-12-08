"""Application Celery du ai-service.

Lancer le worker : celery -A taches.celery_app worker --loglevel=info
Redis sert à la fois de file d'attente (broker) et de stockage des résultats.
"""
import os

from celery import Celery

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

app = Celery("bni_ai", broker=REDIS_URL, backend=REDIS_URL)
app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Africa/Tunis",
    enable_utc=True,
    task_track_started=True,
    result_expires=24 * 3600,
)


@app.task(name="taches.ping")
def ping() -> str:
    """Tâche de test : vérifie que le worker reçoit et exécute les tâches."""
    return "pong"