from datetime import timedelta
import jwt
from app.core.config import settings
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_argon2_password_hashing():
    raw_password = "MySecurePassword2026!"
    hashed = hash_password(raw_password)

    # Argon2id hashes start with $argon2id$
    assert hashed.startswith("$argon2id$")
    assert verify_password(raw_password, hashed) is True
    assert verify_password("WrongPassword!", hashed) is False


def test_jwt_token_creation_and_decoding():
    subject = "12345678-1234-5678-1234-567812345678"
    token = create_access_token(subject=subject, expires_delta=timedelta(minutes=15))

    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == subject
    assert payload["id"] == subject
    assert "exp" in payload


def test_jwt_token_expiration():
    subject = "12345678-1234-5678-1234-567812345678"
    # Create an already expired token (-1 minute)
    expired_token = create_access_token(subject=subject, expires_delta=timedelta(minutes=-1))

    payload = decode_access_token(expired_token)
    assert payload is None


def test_invalid_jwt_signature():
    subject = "12345678-1234-5678-1234-567812345678"
    # Token signed with a different secret
    tampered_token = jwt.encode(
        {"sub": subject, "id": subject},
        "wrong_secret_key_minimum_32_characters_long",
        algorithm="HS256"
    )

    payload = decode_access_token(tampered_token)
    assert payload is None


def test_unauthenticated_request_rejected(client):
    endpoints = [
        ("GET", "/api/diary"),
        ("POST", "/api/diary"),
        ("GET", "/api/auth/me"),
    ]
    for method, path in endpoints:
        if method == "GET":
            resp = client.get(path)
        else:
            resp = client.post(path, json={})
        assert resp.status_code == 401
        assert resp.json()["message"] == "No token, authorization denied"


def test_cors_preflight(client):
    response = client.options(
        "/api/diary",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET"
        }
    )
    assert response.status_code == 200
    assert "access-control-allow-origin" in response.headers
