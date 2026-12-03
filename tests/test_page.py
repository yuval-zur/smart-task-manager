def test_home_page_is_served(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "המשימות שלי" in response.text

def test_javascript_file_is_served(client):
    response = client.get("/app.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]