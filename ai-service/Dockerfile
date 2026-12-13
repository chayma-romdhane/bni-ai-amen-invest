# Image de ai-service. Utilisée par le service « worker » de docker-compose.yml (Celery).
FROM python:3.12-slim
WORKDIR /code
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ingestion ./ingestion
COPY retrieval ./retrieval
COPY graph ./graph
COPY agents ./agents
COPY contracts ./contracts
COPY taches ./taches
COPY plateforme ./plateforme
COPY config ./config
CMD ["python", "-c", "print('ai-service : aucun traitement par défaut, lancer un module avec python -m')"]