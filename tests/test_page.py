import pytest


def test_home_page_is_the_add_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "הוספת משימה" in response.text
    assert 'href="my-tasks.html"' in response.text
    assert 'href="style.css"' in response.text
    assert 'rel="manifest"' in response.text


def test_tasks_page_is_served(client):
    response = client.get("/my-tasks.html")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "המשימות שלי" in response.text
    assert 'href="index.html"' in response.text
    assert 'href="style.css"' in response.text


@pytest.mark.parametrize("path", ["/common.js", "/add.js", "/tasks.js"])
def test_javascript_files_are_served(client, path):
    response = client.get(path)

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]


def test_stylesheet_is_served(client):
    response = client.get("/style.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]

def test_manifest_is_valid_and_its_icons_exist(client):
    response = client.get("/manifest.json")

    assert response.status_code == 200
    manifest = response.json()
    assert manifest["display"] == "standalone"
    assert manifest["start_url"] == "/"

    for icon in manifest["icons"]:
        icon_response = client.get("/" + icon["src"])
        assert icon_response.status_code == 200
        assert icon_response.headers["content-type"] == "image/png"