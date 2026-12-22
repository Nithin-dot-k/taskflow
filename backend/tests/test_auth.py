import uuid

def test_signup_success(client):
    """Happy Path: New user registration works and returns 201."""
    unique_email = f"user_{uuid.uuid4().hex[:6]}@example.com"
    payload = {
        "email": unique_email,
        "password": "strongpassword123"
    }

    response = client.post("/auth/signup", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == unique_email
    assert "id" in data
    # Security check: Never leak password hashes!
    assert "hashed_password" not in data
    assert "password" not in data

def test_signup_duplicate_email_fails(client):
    """Sad Path: Cannot register with an email that is already taken."""
    unique_email = f"dup_{uuid.uuid4().hex[:6]}@example.com"
    payload = {
        "email": unique_email,
        "password": "strongpassword123"
    }

    # First registration should succeed
    first_response = client.post("/auth/signup", json=payload)
    assert first_response.status_code == 201

    # Second registration with the same email must fail!
    second_response = client.post("/auth/signup", json=payload)
    assert second_response.status_code == 400
    assert "Email is already registered" in second_response.json()["detail"]

def test_signup_short_password_fails(client):
    """Sad Path: Password under 8 characters must be rejected by Pydantic."""
    payload = {
        "email": "short@example.com",
        "password": "123"  # Only 3 characters
    }

    response = client.post("/auth/signup", json=payload)
    assert response.status_code == 422

def test_login_success(client):
    """Happy Path: User can log in and receive a JWT access token."""
    email = f"login_{uuid.uuid4().hex[:6]}@example.com"
    password = "correctpassword123"

    # 1. Create the user
    signup_res = client.post("/auth/signup", json={"email": email, "password": password})
    assert signup_res.status_code == 201

    # 2. Log in using OAuth2 Form Data (data=..., not json=...)
    login_res = client.post("/auth/login", data={"username": email, "password": password})
    assert login_res.status_code == 200

    token_data = login_res.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    assert len(token_data["access_token"]) > 20

def test_login_wrong_password_fails(client):
    """Sad Path: Wrong password returns 401 Unauthorized."""
    email = f"wrong_{uuid.uuid4().hex[:6]}@example.com"

    # 1. Create the user
    client.post("/auth/signup", json={"email": email, "password": "realpassword123"})

    # 2. Attempt login with the wrong password
    login_res = client.post("/auth/login", data={"username": email, "password": "WRONG_PASSWORD"})
    assert login_res.status_code == 401
    assert "Incorrect email or password" in login_res.json()["detail"]