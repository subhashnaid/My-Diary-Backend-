def test_register_user_success(client):
    response = client.post(
        "/api/auth/register",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "securepassword123"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "User registered successfully"


def test_register_duplicate_email(client, registered_user):
    response = client.post(
        "/api/auth/register",
        json={
            "username": "anotheruser",
            "email": registered_user["email"],
            "password": "password123"
        }
    )
    assert response.status_code == 409
    data = response.json()
    assert "Email already exists" in data["detail"]
    assert "Email already exists" in data["message"]


def test_register_duplicate_username(client, registered_user):
    response = client.post(
        "/api/auth/register",
        json={
            "username": registered_user["username"],
            "email": "different@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 409
    data = response.json()
    assert "Username already taken" in data["detail"]


def test_register_invalid_data(client):
    # Short username and short password
    response = client.post(
        "/api/auth/register",
        json={
            "username": "ab",
            "email": "not-an-email",
            "password": "12"
        }
    )
    assert response.status_code == 422


def test_login_success(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"]
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "token" in data
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == registered_user["email"]
    assert data["user"]["username"] == registered_user["username"]
    assert "id" in data["user"]


def test_login_invalid_password(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": registered_user["email"],
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401
    data = response.json()
    assert data["message"] == "Invalid credentials"


def test_login_nonexistent_user(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "ghost@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 401
    data = response.json()
    assert data["message"] == "Invalid credentials"


def test_get_me_success(client, auth_headers, registered_user):
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == registered_user["email"]
    assert data["username"] == registered_user["username"]
    assert "id" in data
    assert "created_at" in data


def test_get_me_unauthorized(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401
