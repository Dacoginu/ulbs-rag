

def test_rejects_invalid_url():
    r = client.post("/documents", json={"title": "X", "source_url": "nu-e-url"})
    assert r.status_code == 422