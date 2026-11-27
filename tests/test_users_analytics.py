from tests.conftest import auth_header


def test_users_admin_only_list(client, admin_user, regular_user):
    user_headers = auth_header(client, "user@example.com", "userpass")
    admin_headers = auth_header(client, "admin@example.com", "adminpass")

    denied = client.get("/users", headers=user_headers)
    assert denied.status_code == 403

    ok = client.get("/users", headers=admin_headers)
    assert ok.status_code == 200
    assert len(ok.json()) >= 2


def test_analytics_endpoints(client, admin_user, regular_user):
    admin_headers = auth_header(client, "admin@example.com", "adminpass")
    user_headers = auth_header(client, "user@example.com", "userpass")

    book = client.post(
        "/books",
        json={"title": "Popular", "author": "Author", "year": 2020, "genre": "Drama"},
        headers=admin_headers,
    ).json()
    rental = client.post("/rentals", json={"book_id": book["id"]}, headers=user_headers)
    assert rental.status_code == 201
    client.post(f"/rentals/{rental.json()['id']}/return", headers=user_headers)

    popular = client.get("/analytics/popular-books", headers=user_headers)
    assert popular.status_code == 200
    assert popular.json()[0]["rentals_count"] == 1

    by_genre = client.get("/analytics/by-genre", headers=user_headers)
    assert by_genre.status_code == 200
    assert by_genre.json()[0]["genre"] == "Drama"

    by_status = client.get("/analytics/by-status", headers=admin_headers)
    assert by_status.status_code == 200
    assert sum(item["count"] for item in by_status.json()) == 1
