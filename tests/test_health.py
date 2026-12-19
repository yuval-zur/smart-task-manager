def test_health_version_is_local_by_default(client, monkeypatch):
    monkeypatch.delenv("RENDER_GIT_COMMIT", raising=False)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "local"}


def test_health_version_is_short_commit(client, monkeypatch):
    monkeypatch.setenv("RENDER_GIT_COMMIT", "abcdef1234567890")

    response = client.get("/health")

    assert response.json()["version"] == "abcdef1"