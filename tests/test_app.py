import subprocess

import pytest

from app import app


@pytest.fixture()
def client():
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


def test_rejects_missing_script(client):
    response = client.post("/execute", json={})

    assert response.status_code == 400
    assert response.get_json() == {
        "error": 'Invalid request, expected {"script": "..."}'
    }


def test_rejects_empty_script(client):
    response = client.post("/execute", json={"script": "  "})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Script cannot be empty"}


def test_requires_main_function(client):
    response = client.post("/execute", json={"script": "answer = 42"})

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "Script must contain a 'main()' function"
    }


def test_executes_main_and_parses_dictionary(client):
    response = client.post(
        "/execute",
        json={"script": "def main():\n    return {'sum': 2 + 2}"},
    )

    assert response.status_code == 200
    assert response.get_json()["result"] == {"sum": 4}
    assert response.get_json()["stderr"] == ""


def test_parses_python_literal_output(client):
    response = client.post(
        "/execute",
        json={"script": "def main():\n    return (1, 2)"},
    )

    assert response.status_code == 200
    assert response.get_json()["result"] == [1, 2]


def test_rejects_unparseable_output(client):
    response = client.post(
        "/execute",
        json={"script": "def main():\n    return object()"},
    )

    assert response.status_code == 400
    assert "not valid JSON or Python object" in response.get_json()["error"]


def test_reports_timeout(client, monkeypatch):
    def raise_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="python", timeout=15)

    monkeypatch.setattr("app.subprocess.run", raise_timeout)

    response = client.post(
        "/execute",
        json={"script": "def main():\n    return None"},
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "Script execution timed out"}
