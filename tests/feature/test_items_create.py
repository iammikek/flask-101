def test_create_item(client, auth_headers):
    response = client.post(
        "/items",
        json={"name": "Widget", "description": "A nice widget", "price": 9.99},
        headers=auth_headers,
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["name"] == "Widget"
    assert body["description"] == "A nice widget"
    assert body["price"] == 9.99
    assert body["id"] >= 1


def test_create_item_without_auth(client):
    response = client.post("/items", json={"name": "Widget", "price": 9.99})
    assert response.status_code == 401


def test_get_missing_item_returns_404(client):
    response = client.get("/items/99")
    assert response.status_code == 404
    assert response.get_json()["code"] == "ITEM_NOT_FOUND"


def test_delete_item(client, auth_headers):
    created = client.post(
        "/items",
        json={"name": "To Delete", "price": 1.0},
        headers=auth_headers,
    )
    item_id = created.get_json()["id"]

    deleted = client.delete(f"/items/{item_id}", headers=auth_headers)
    assert deleted.status_code == 204
    assert deleted.data == b""

    missing = client.get(f"/items/{item_id}")
    assert missing.status_code == 404
