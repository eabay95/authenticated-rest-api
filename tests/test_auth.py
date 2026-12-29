from datetime import timedelta

from app.security import create_access_token


def register_user(
    client,
    username="elias",
    email="elias@example.com",
    password="StrongPassword123!"
):
    return client.post(
        "/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password
        }
    )


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_register_success(client):
    response = register_user(client)

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "elias"
    assert "password" not in data
    assert "hashed_password" not in data


def test_duplicate_username(client):
    register_user(client)

    response = register_user(
        client,
        email="another@example.com"
    )

    assert response.status_code == 409


def test_duplicate_email(client):
    register_user(client)

    response = register_user(
        client,
        username="anotheruser"
    )

    assert response.status_code == 409


def test_invalid_registration(client):
    response = register_user(
        client,
        email="invalid-email"
    )

    assert response.status_code == 422


def test_login_success(client):
    register_user(client)

    response = client.post(
        "/auth/login",
        json={
            "username": "elias",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_wrong_password(client):
    register_user(client)

    response = client.post(
        "/auth/login",
        json={
            "username": "elias",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_nonexistent_user(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "unknown",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_current_user(client, account_factory):
    user, headers = account_factory()

    response = client.get(
        "/users/me",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == user["id"]


def test_missing_token(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        "/users/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_expired_token(client, account_factory):
    user, _ = account_factory()

    token = create_access_token(
        user["id"],
        expires_delta=timedelta(seconds=-1)
    )

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_token_for_nonexistent_user(client):
    token = create_access_token(99999)

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_password_whitespace_preserved(client):
    password = " StrongPassword123! "

    response = register_user(
        client,
        password=password
    )

    assert response.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "username": "elias",
            "password": password
        }
    )

    assert response.status_code == 200