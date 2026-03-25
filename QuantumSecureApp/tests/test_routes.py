from backend import create_app


def test_index_route():
    app = create_app()
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200


def test_optimizer_api_validation():
    app = create_app()
    client = app.test_client()
    resp = client.post("/api/optimize", json={})
    assert resp.status_code == 400
