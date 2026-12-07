# Image de ai-service. Pas encore déclarée dans docker-compose.yml :
# elle y sera ajoutée quand un traitement devra tourner en continu (phase 1 et suivantes).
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
CMD ["python", "-c", "print('ai-service : aucun traitement par défaut, lancer un module avec python -m')"]
