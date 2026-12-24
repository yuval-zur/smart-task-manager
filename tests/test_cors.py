def test_cross_origin_request_gets_no_cors_header(client):
    response = client.get("/tasks", headers={"Origin": "https://evil.example"})

    assert "access-control-allow-origin" not in response.headers


def test_preflight_request_is_not_approved(client):
    response = client.options(
        "/tasks",
        headers={
            "Origin": "https://evil.example",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert "access-control-allow-origin" not in response.headers