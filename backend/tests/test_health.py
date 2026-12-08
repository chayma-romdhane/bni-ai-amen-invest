from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_liveness():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_services_liste_les_cinq_services(monkeypatch):
    from app import health

    for nom in ("postgres", "neo4j", "minio", "redis", "opensearch"):
        monkeypatch.setattr(health, f"check_{nom}", lambda: "ok")
    r = client.get("/health/services")
    assert r.status_code == 200
    corps = r.json()
    assert corps["status"] == "ok"
    assert set(corps["services"]) == {"postgres", "neo4j", "minio", "redis", "opensearch"}


def test_services_degrade_si_un_service_echoue(monkeypatch):
    from app import health

    for nom in ("postgres", "neo4j", "minio", "opensearch"):
        monkeypatch.setattr(health, f"check_{nom}", lambda: "ok")

    def redis_en_panne():
        raise ConnectionError("connexion refusée")

    monkeypatch.setattr(health, "check_redis", redis_en_panne)
    corps = client.get("/health/services").json()
    assert corps["status"] == "degraded"
    assert corps["services"]["redis"].startswith("ERREUR")