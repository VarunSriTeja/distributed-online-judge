def test_signup_success(client):
    response = client.post(
        "/auth/signup",
        json={"name": "Alice", "email": "alice@example.com", "password": "secret123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["role"] == "USER"
    assert "hashed_password" not in data


def test_signup_duplicate_email(client):
    payload = {"name": "Alice", "email": "alice@example.com", "password": "secret123"}
    client.post("/auth/signup", json=payload)
    response = client.post("/auth/signup", json=payload)
    assert response.status_code == 400


def test_login_success(client):
    client.post(
        "/auth/signup",
        json={"name": "Bob", "email": "bob@example.com", "password": "secret123"},
    )
    response = client.post("/auth/login", json={"email": "bob@example.com", "password": "secret123"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(client):
    client.post(
        "/auth/signup",
        json={"name": "Bob", "email": "bob@example.com", "password": "secret123"},
    )
    response = client.post("/auth/login", json={"email": "bob@example.com", "password": "wrongpass"})
    assert response.status_code == 401


def test_me_with_valid_token(client):
    client.post(
        "/auth/signup",
        json={"name": "Carol", "email": "carol@example.com", "password": "secret123"},
    )
    login_resp = client.post("/auth/login", json={"email": "carol@example.com", "password": "secret123"})
    token = login_resp.json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "carol@example.com"


def test_me_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
