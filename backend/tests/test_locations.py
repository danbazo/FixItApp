def test_admin_creates_full_hierarchy(client, neighborhood_id):
    assert neighborhood_id is not None


def test_regular_user_cannot_create_province(client, make_user):
    response = client.post("/provinces", json={"name": "Córdoba"}, headers=make_user())
    assert response.status_code == 403


def test_list_requires_login(client):
    assert client.get("/neighborhoods").status_code == 401


def test_duplicate_province_returns_409(client, admin_headers):
    client.post("/provinces", json={"name": "Córdoba"}, headers=admin_headers)
    response = client.post("/provinces", json={"name": "Córdoba"}, headers=admin_headers)
    assert response.status_code == 409


def test_city_with_unknown_province_returns_400(client, admin_headers):
    response = client.post("/cities", json={"name": "X", "province_id": 9999}, headers=admin_headers)
    assert response.status_code == 400


def test_list_neighborhoods_filtered_by_city(client, admin_headers, make_user, neighborhood_id):
    user = make_user("otro@example.com")
    all_items = client.get("/neighborhoods", headers=user).json()
    city_id = all_items[0]["city_id"]
    assert len(client.get(f"/neighborhoods?city_id={city_id}", headers=user).json()) == 1
    assert client.get("/neighborhoods?city_id=9999", headers=user).json() == []


def test_cannot_delete_city_with_neighborhoods(client, admin_headers, neighborhood_id):
    city_id = client.get("/neighborhoods", headers=admin_headers).json()[0]["city_id"]
    response = client.delete(f"/cities/{city_id}", headers=admin_headers)
    assert response.status_code == 409

def test_cannot_delete_province_with_cities(client, admin_headers, neighborhood_id):
    province_id = client.get("/provinces", headers=admin_headers).json()[0]["id"]
    response = client.delete(f"/provinces/{province_id}", headers=admin_headers)
    assert response.status_code == 409