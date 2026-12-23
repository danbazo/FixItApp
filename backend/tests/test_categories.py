CATEGORY = {
    "name": "Plomería",
    "description": "Reparaciones de cañerías",
    "requires_certification": False,
}


def test_admin_can_create_category(client, admin_headers):
    response = client.post("/categories/", json=CATEGORY, headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Plomería"


def test_regular_user_cannot_create_category(client, make_user):
    response = client.post("/categories/", json=CATEGORY, headers=make_user())
    assert response.status_code == 403


def test_list_categories_requires_login(client):
    assert client.get("/categories/").status_code == 401


def test_list_categories_as_user(client, admin_headers, make_user):
    client.post("/categories/", json=CATEGORY, headers=admin_headers)
    response = client.get("/categories/", headers=make_user("otro@example.com"))
    assert response.status_code == 200
    assert len(response.json()) == 1