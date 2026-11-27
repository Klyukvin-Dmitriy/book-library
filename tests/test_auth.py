from tests.conftest import auth_header


def test_register_and_login(client):
    response = client.post(
        "/auth/register",
        json={
                "email": "new@example.com",
                "password": "secret12",
                "full_name": "New User",
                "role": "admin",
            },
        )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "new@example.com"
    assert body["role"] == "user"  # public register cannot become admin

    login = client.post("/auth/login", data={"username": "new@example.com", "password": "secret12"})
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_me_requires_auth(client, regular_user):
    denied = client.get("/auth/me")
    assert denied.status_code == 401

    headers = auth_header(client, "user@example.com", "userpass")
    ok = client.get("/auth/me", headers=headers)
    assert ok.status_code == 200
    assert ok.json()["email"] == "user@example.com"
