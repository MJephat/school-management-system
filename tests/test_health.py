def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Welcome to the School Management System API"
    )


def test_health_endpoint(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
