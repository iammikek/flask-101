def test_empty_paginated_list(client):
    response = client.get("/items")
    assert response.status_code == 200
    assert response.get_json() == {"items": [], "total": 0, "skip": 0, "limit": 10}


def test_pagination(client, auth_headers):
    for name, price in [("A", 1.0), ("B", 2.0), ("C", 3.0)]:
        response = client.post(
            "/items",
            json={"name": name, "price": price},
            headers=auth_headers,
        )
        assert response.status_code == 201

    response = client.get("/items?skip=1&limit=2")
    assert response.status_code == 200
    body = response.get_json()
    assert body["total"] == 3
    assert body["skip"] == 1
    assert body["limit"] == 2
    assert len(body["items"]) == 2
    assert body["items"][0]["name"] == "B"
    assert body["items"][1]["name"] == "C"


def test_invalid_limit_returns_422(client):
    response = client.get("/items?limit=101")
    assert response.status_code == 422
