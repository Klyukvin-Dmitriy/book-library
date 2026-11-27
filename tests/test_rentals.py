from tests.conftest import auth_header


def test_rent_and_return_flow(client, admin_user, regular_user):
    admin_headers = auth_header(client, "admin@example.com", "adminpass")
    user_headers = auth_header(client, "user@example.com", "userpass")

    book = client.post(
        "/books",
        json={"title": "Dune", "author": "Herbert", "year": 1965, "genre": "Sci-Fi"},
        headers=admin_headers,
    ).json()

    rental = client.post("/rentals", json={"book_id": book["id"], "days": 7}, headers=user_headers)
    assert rental.status_code == 201
    rental_id = rental.json()["id"]
    assert rental.json()["status"] == "active"

    book_after = client.get(f"/books/{book['id']}", headers=user_headers).json()
    assert book_after["status"] == "rented"

    conflict = client.post("/rentals", json={"book_id": book["id"]}, headers=user_headers)
    assert conflict.status_code == 409

    returned = client.post(f"/rentals/{rental_id}/return", headers=user_headers)
    assert returned.status_code == 200
    assert returned.json()["status"] == "returned"

    book_free = client.get(f"/books/{book['id']}", headers=user_headers).json()
    assert book_free["status"] == "available"


def test_user_sees_only_own_rentals(client, admin_user, regular_user, db_session):
    from app.core.security import hash_password
    from app.models.enums import UserRole
    from app.models.user import User

    other = User(
        email="other@example.com",
        hashed_password=hash_password("otherpass"),
        full_name="Other",
        role=UserRole.USER.value,
    )
    db_session.add(other)
    db_session.commit()

    admin_headers = auth_header(client, "admin@example.com", "adminpass")
    user_headers = auth_header(client, "user@example.com", "userpass")
    other_headers = auth_header(client, "other@example.com", "otherpass")

    book1 = client.post(
        "/books",
        json={"title": "Book1", "author": "A", "year": 2000, "genre": "G"},
        headers=admin_headers,
    ).json()
    book2 = client.post(
        "/books",
        json={"title": "Book2", "author": "B", "year": 2001, "genre": "G"},
        headers=admin_headers,
    ).json()

    client.post("/rentals", json={"book_id": book1["id"]}, headers=user_headers)
    client.post("/rentals", json={"book_id": book2["id"]}, headers=other_headers)

    mine = client.get("/rentals", headers=user_headers).json()
    assert len(mine) == 1
    assert mine[0]["book_id"] == book1["id"]

    all_rentals = client.get("/rentals", headers=admin_headers).json()
    assert len(all_rentals) == 2
