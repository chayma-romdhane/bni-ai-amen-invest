from taches.celery_app import app, ping


def test_ping_en_mode_synchrone():
    app.conf.task_always_eager = True
    try:
        assert ping.delay().get(timeout=1) == "pong"
    finally:
        app.conf.task_always_eager = False


def test_configuration_json():
    assert app.conf.task_serializer == "json"
    assert "taches.ping" in app.tasks