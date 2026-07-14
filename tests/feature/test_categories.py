def test_create_category(client, auth_headers):
    response = client.post(
        "/categories",
        json={"name": "Tools", "description": "Hand tools"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["id"] >= 1
    assert body["name"] == "Tools"
    assert body["description"] == "Hand tools"


def test_create_category_without_auth(client):
    response = client.post("/categories", json={"name": "Tools"})
    assert response.status_code == 401


def test_create_category_rejects_duplicate_name(client, auth_headers):
    assert client.post("/categories", json={"name": "foo"}, headers=auth_headers).status_code == 201
    response = client.post(
        "/categories",
        json={"name": "foo", "description": "duplicate"},
        headers=auth_headers,
    )
    assert response.status_code == 409
    assert response.get_json()["code"] == "CATEGORY_NAME_EXISTS"


def test_list_categories(client, auth_headers):
    created = client.post("/categories", json={"name": "Books"}, headers=auth_headers)
    assert created.status_code == 201
    response = client.get("/categories")
    assert response.status_code == 200
    body = response.get_json()
    assert body["total"] == 1
    assert body["items"][0]["name"] == "Books"
