import io
import uuid
import pytest
from app.models.diary import DiaryEntry
from datetime import date, timedelta


def test_get_profile_requires_auth(client):
    response = client.get("/api/profile")
    assert response.status_code == 401


def test_get_profile_and_preferences(client, auth_headers):
    response = client.get("/api/profile", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "username" in data
    assert "email" in data
    assert "preferences" in data
    assert data["preferences"]["theme"] in ("light", "dark", "system")


def test_update_profile_and_preferences(client, auth_headers):
    # Update username and theme
    response = client.put(
        "/api/profile",
        json={
            "username": "updated_user",
            "theme": "dark",
            "notifications_enabled": False,
            "reminder_time": "21:30"
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "updated_user"
    assert data["preferences"]["theme"] == "dark"
    assert data["preferences"]["notifications_enabled"] is False


def test_profile_statistics(client, auth_headers, db_session):
    # Get current user ID by querying /api/profile
    prof = client.get("/api/profile", headers=auth_headers).json()
    user_id = uuid.UUID(prof["id"])

    # Create dummy entries across consecutive days
    today = date.today()
    entry1 = DiaryEntry(
        id=uuid.uuid4(),
        user_id=user_id,
        title="Day 1",
        content="This is the first day entry with seven words",
        entry_date=today
    )
    entry2 = DiaryEntry(
        id=uuid.uuid4(),
        user_id=user_id,
        title="Day 2",
        content="Second day writing thoughts and reflections today",
        entry_date=today - timedelta(days=1)
    )
    db_session.add(entry1)
    db_session.add(entry2)
    db_session.commit()

    stats_resp = client.get("/api/profile/statistics", headers=auth_headers)
    assert stats_resp.status_code == 200
    stats = stats_resp.json()
    assert stats["total_entries"] >= 2
    assert stats["total_words"] > 0
    assert stats["current_streak"] >= 2
    assert stats["longest_streak"] >= 2


def test_export_data(client, auth_headers):
    response = client.get("/api/profile/export", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "user" in data
    assert "preferences" in data
    assert "statistics" in data
    assert "diary_entries" in data


def test_change_password(client, auth_headers):
    # Valid change
    resp = client.put(
        "/api/profile/password",
        json={"current_password": "Password123!", "new_password": "newpassword456"},
        headers=auth_headers
    )
    assert resp.status_code == 200

    # Wrong current password
    resp_bad = client.put(
        "/api/profile/password",
        json={"current_password": "wrongpassword", "new_password": "anotherpassword789"},
        headers=auth_headers
    )
    assert resp_bad.status_code == 400


def test_avatar_upload_and_delete(client, auth_headers):
    # Test uploading avatar file
    fake_image = io.BytesIO(b"fake image bytes content")
    response = client.post(
        "/api/profile/avatar",
        files={"file": ("test.png", fake_image, "image/png")},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "avatar_url" in data
    assert data["avatar_url"] is not None

    # Test deleting avatar
    del_resp = client.delete("/api/profile/avatar", headers=auth_headers)
    assert del_resp.status_code == 200

    # Check profile
    prof_resp = client.get("/api/profile", headers=auth_headers)
    assert prof_resp.json()["avatar_url"] is None
