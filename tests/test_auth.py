from fastapi import status
from app.models.user import User


def test_register_and_login_flow(client, db_session):
    # 1. Register new user directly with email & password
    payload = {
        "name": "Ramesh Kumar",
        "email": "ramesh@example.com",
        "password": "strongpassword123",
    }
    response = client.post("/auth/register", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "ramesh@example.com"
    assert data["user"]["is_verified"] is True

    # 2. Check user in database
    user = db_session.query(User).filter(User.email == "ramesh@example.com").first()
    assert user is not None
    assert user.is_verified is True

    # 3. Login with email & password
    login_resp = client.post("/auth/login", json={"email": "ramesh@example.com", "password": "strongpassword123"})
    assert login_resp.status_code == status.HTTP_200_OK
    assert "access_token" in login_resp.json()


def test_login_invalid_password(client, test_user):
    resp = client.post("/auth/login", json={"email": test_user.email, "password": "wrongpassword"})
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED


def test_auth_me(client, test_user, auth_headers):
    resp = client.get("/auth/me", headers=auth_headers)
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["email"] == test_user.email
    assert data["name"] == test_user.name


def test_reset_password(client, test_user):
    # Reset password directly
    reset_resp = client.post("/auth/reset-password", json={
        "email": test_user.email,
        "new_password": "newsuperpassword456",
    })
    assert reset_resp.status_code == status.HTTP_200_OK

    # Login with new password
    login_resp = client.post("/auth/login", json={
        "email": test_user.email,
        "password": "newsuperpassword456",
    })
    assert login_resp.status_code == status.HTTP_200_OK
