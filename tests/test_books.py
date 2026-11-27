from tests.conftest import auth_header


def _create_book(client, headers, **overrides):
    payload = {
        "title": "War and Peace",
        "author": "Tolstoy",
        "year": 1869,
        "genre": "Novel",
    }
    payload.update(overrides)
    return client.post("/books", json=payload, headers=headers)


def test_books_crud_and_filters(client, admin_user, regular_user):
    admin_headers = auth_header(client, "admin@example.com", "adminpass")
    user_headers = auth_header(client, "user@example.com", "userpass")

    forbidden = _create_book(client, user_headers)
    assert forbidden.status_code == 403

    created = _create_book(client, admin_headers)
    assert created.status_code == 201
    book_id = created.json()["id"]

    _create_book(
        client,
        admin_headers,
        title="Anna Karenina",
        author="Leo Tolstoy",
        year=1877,
        genre="Novel",
    )
    _create_book(client, admin_headers, title="Clean Code", author="Martin", year=2008, genre="Tech")

    listed = client.get("/books", headers=user_headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 3

    filtered = client.get("/books", params={"genre": "tech"}, headers=user_headers)
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1
    assert filtered.json()[0]["author"] == "Martin"

    searched = client.get("/books", params={"q": "War and Peace"}, headers=user_headers)
    assert searched.status_code == 200
    assert len(searched.json()) == 1

    year_search = client.get("/books", params={"q": "1869"}, headers=user_headers)
    assert year_search.status_code == 200
    assert year_search.json()[0]["title"] == "War and Peace"

    updated = client.patch(
        f"/books/{book_id}",
        json={"title": "War & Peace"},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "War & Peace"

    deleted = client.delete(f"/books/{book_id}", headers=admin_headers)
    assert deleted.status_code == 204


def test_sql_injection_in_search_is_safe(client, admin_user, regular_user):
    admin_headers = auth_header(client, "admin@example.com", "adminpass")
    user_headers = auth_header(client, "user@example.com", "userpass")
    _create_book(client, admin_headers)

    malicious = "'; DROP TABLE books; --"
    response = client.get("/books", params={"q": malicious}, headers=user_headers)
    assert response.status_code == 200
    assert response.json() == []

    # Table still works
    still_there = client.get("/books", headers=user_headers)
    assert still_there.status_code == 200
    assert len(still_there.json()) == 1
