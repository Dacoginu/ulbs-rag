from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["db"] == "ok"


def test_create_and_list_document():
    r = client.post("/documents", json={"title": "Regulament ULBS"})
    assert r.status_code == 201
    doc_id = r.json()["id"]
    ids = [d["id"] for d in client.get("/documents").json()]
    assert doc_id in ids


def test_rejects_empty_title():
    r = client.post("/documents", json={"title": ""})
    assert r.status_code == 422

    

def test_rejects_invalid_url():
    r = client.post("/documents", json={"title": "X", "source_url": "nu-e-url"})
    assert r.status_code == 422