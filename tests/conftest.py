import os
import sys
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Prepend backend to sys.path so app can be imported
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set test environment
TEST_DB_URL = os.environ.get("TEST_DATABASE_URL", "sqlite:///:memory:")
os.environ["DATABASE_URL"] = TEST_DB_URL
os.environ["JWT_SECRET"] = "09bec4d83bbc363d88b9fdd61d75738e61f0f38c317e5b6ef3e6191ed2629571"

from app.database.base import Base
from app.database.connection import get_db
from app.main import app

# Create test engine (in-memory by default or remote test Supabase database)
connect_args = {"check_same_thread": False} if TEST_DB_URL.startswith("sqlite") else {}
poolclass = StaticPool if TEST_DB_URL.startswith("sqlite") else None

TEST_ENGINE = create_engine(
    TEST_DB_URL,
    connect_args=connect_args,
    **({"poolclass": poolclass} if poolclass else {})
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=TEST_ENGINE)
    yield
    Base.metadata.drop_all(bind=TEST_ENGINE)


@pytest.fixture()
def db_session():
    connection = TEST_ENGINE.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def registered_user(client):
    user_data = {
        "username": "johndoe",
        "email": "johndoe@example.com",
        "password": "Password123!"
    }
    resp = client.post("/api/auth/register", json=user_data)
    assert resp.status_code == 201
    return user_data


@pytest.fixture()
def auth_headers(client, registered_user):
    resp = client.post(
        "/api/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]}
    )
    assert resp.status_code == 200
    token = resp.json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def second_user_headers(client):
    user2_data = {
        "username": "janedoe",
        "email": "janedoe@example.com",
        "password": "Password456!"
    }
    resp = client.post("/api/auth/register", json=user2_data)
    assert resp.status_code == 201

    login_resp = client.post(
        "/api/auth/login",
        json={"email": user2_data["email"], "password": user2_data["password"]}
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["token"]
    return {"Authorization": f"Bearer {token}"}
