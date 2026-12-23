CATEGORY = {
    "name": "Electricidad",
    "description": "Instalaciones eléctricas",
    "requires_certification": False,
}


def create_category(client, admin_headers):
    return client.post("/categories/", json=CATEGORY, headers=admin_headers).json()["id"]


def create_profile(client, headers, category_id, zones=None):
    return client.post(
        "/technicians/",
        json={
            "description": "Electricista matriculado",
            "work_zones_ids": zones or [],
            "categories_ids": [category_id],
        },
        headers=headers,
    )


def test_create_technician_profile(client, make_user, admin_headers):
    category_id = create_category(client, admin_headers)
    response = create_profile(client, make_user("tec@example.com"), category_id)
    assert response.status_code == 200
    body = response.json()
    assert body["categories_ids"] == [category_id]
    assert body["rating_count"] == 0


def test_get_my_profile(client, make_user, admin_headers):
    category_id = create_category(client, admin_headers)
    headers = make_user("tec@example.com")
    create_profile(client, headers, category_id)
    response = client.get("/technicians/mine", headers=headers)
    assert response.status_code == 200
    assert response.json()["description"] == "Electricista matriculado"


def test_get_my_profile_404_without_profile(client, make_user):
    response = client.get("/technicians/mine", headers=make_user("tec@example.com"))
    assert response.status_code == 404


def test_create_profile_requires_login(client):
    response = client.post("/technicians/", json={
        "description": "x", "work_zones_ids": [], "categories_ids": [],
    })
    assert response.status_code == 401


def test_cannot_update_someone_elses_profile(client, make_user, admin_headers):
    category_id = create_category(client, admin_headers)
    owner = make_user("tec1@example.com")
    intruder = make_user("tec2@example.com")
    tech_id = create_profile(client, owner, category_id).json()["id"]

    response = client.patch(
        f"/technicians/{tech_id}",
        json={"description": "Hackeado"},
        headers=intruder,
    )
    assert response.status_code == 403


def test_cannot_create_two_profiles(client, make_user, admin_headers):
    category_id = create_category(client, admin_headers)
    headers = make_user("tec@example.com")
    create_profile(client, headers, category_id)
    second = create_profile(client, headers, category_id)
    assert second.status_code == 400


def test_unknown_category_is_rejected_without_side_effects(client, make_user):
    headers = make_user("tec@example.com")
    response = create_profile(client, headers, category_id=9999)
    assert response.status_code == 400
    assert client.get("/technicians/mine", headers=headers).status_code == 404


def test_unknown_neighborhood_is_rejected(client, make_user, admin_headers):
    category_id = create_category(client, admin_headers)
    headers = make_user("tec@example.com")
    response = create_profile(client, headers, category_id, zones=[9999])
    assert response.status_code == 400
    assert client.get("/technicians/mine", headers=headers).status_code == 404


def test_match_returns_technician_for_category_and_zone(
    client, make_user, admin_headers, neighborhood_id
):
    category_id = create_category(client, admin_headers)
    tech = make_user("tec@example.com")
    tech_id = create_profile(client, tech, category_id, zones=[neighborhood_id]).json()["id"]

    response = client.get(
        f"/technicians/match?category_id={category_id}&neighborhood_id={neighborhood_id}"
    )
    assert response.status_code == 200
    assert [t["id"] for t in response.json()] == [tech_id]


def test_match_excludes_other_zone_and_category(
    client, make_user, admin_headers, neighborhood_id
):
    category_id = create_category(client, admin_headers)
    create_profile(client, make_user("tec@example.com"), category_id, zones=[neighborhood_id])

    other_zone = client.get(f"/technicians/match?category_id={category_id}&neighborhood_id=9999")
    other_category = client.get(f"/technicians/match?category_id=9999&neighborhood_id={neighborhood_id}")
    assert other_zone.json() == []
    assert other_category.json() == []