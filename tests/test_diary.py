import uuid


def test_create_diary_entry(client, auth_headers):
    payload = {
        "title": "First Day in Kyoto",
        "content": "Visited the Fushimi Inari shrine today. The red torii gates were stunning.",
        "entry_date": "2026-11-14"
    }
    response = client.post("/api/diary", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "Entry created"
    assert "entryId" in data
    assert data["title"] == payload["title"]
    assert data["content"] == payload["content"]
    assert data["entry_date"] == payload["entry_date"]


def test_get_user_diary_entries(client, auth_headers):
    # Create two entries
    client.post(
        "/api/diary",
        json={"title": "Day 1", "content": "Content 1", "entry_date": "2026-11-01"},
        headers=auth_headers
    )
    client.post(
        "/api/diary",
        json={"title": "Day 2", "content": "Content 2", "entry_date": "2026-11-02"},
        headers=auth_headers
    )

    response = client.get("/api/diary", headers=auth_headers)
    assert response.status_code == 200
    entries = response.json()
    assert isinstance(entries, list)
    assert len(entries) >= 2
    # Verify ordering: Day 2 (Nov 2) should precede Day 1 (Nov 1)
    dates = [e["entry_date"] for e in entries]
    assert dates == sorted(dates, reverse=True)


def test_get_specific_diary_entry(client, auth_headers):
    create_resp = client.post(
        "/api/diary",
        json={"title": "Specific Note", "content": "Detailed memory", "entry_date": "2026-11-10"},
        headers=auth_headers
    )
    entry_id = create_resp.json()["entryId"]

    response = client.get(f"/api/diary/{entry_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == entry_id
    assert data["title"] == "Specific Note"
    assert data["content"] == "Detailed memory"


def test_update_diary_entry(client, auth_headers):
    create_resp = client.post(
        "/api/diary",
        json={"title": "Original Title", "content": "Original content", "entry_date": "2026-11-05"},
        headers=auth_headers
    )
    entry_id = create_resp.json()["entryId"]

    update_payload = {
        "title": "Updated Title",
        "content": "Updated content goes here",
        "entry_date": "2026-11-06"
    }
    response = client.put(f"/api/diary/{entry_id}", json=update_payload, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Entry updated"
    assert data["entry"]["title"] == "Updated Title"
    assert data["entry"]["content"] == "Updated content goes here"
    assert data["entry"]["entry_date"] == "2026-11-06"


def test_delete_diary_entry(client, auth_headers):
    create_resp = client.post(
        "/api/diary",
        json={"title": "To Delete", "content": "Will be removed", "entry_date": "2026-11-05"},
        headers=auth_headers
    )
    entry_id = create_resp.json()["entryId"]

    del_resp = client.delete(f"/api/diary/{entry_id}", headers=auth_headers)
    assert del_resp.status_code == 200
    assert del_resp.json()["message"] == "Entry deleted"

    # Verify 404 after deletion
    get_resp = client.get(f"/api/diary/{entry_id}", headers=auth_headers)
    assert get_resp.status_code == 404


def test_access_another_user_diary_forbidden(client, auth_headers, second_user_headers):
    # User 1 creates an entry
    create_resp = client.post(
        "/api/diary",
        json={"title": "User 1 Secret", "content": "Private thoughts", "entry_date": "2026-11-12"},
        headers=auth_headers
    )
    entry_id = create_resp.json()["entryId"]

    # User 2 tries to GET User 1's entry
    get_resp = client.get(f"/api/diary/{entry_id}", headers=second_user_headers)
    assert get_resp.status_code == 403
    assert get_resp.json()["message"] == "Unauthorized"

    # User 2 tries to PUT User 1's entry
    put_resp = client.put(
        f"/api/diary/{entry_id}",
        json={"title": "Hacked Title"},
        headers=second_user_headers
    )
    assert put_resp.status_code == 403
    assert put_resp.json()["message"] == "Unauthorized"

    # User 2 tries to DELETE User 1's entry
    del_resp = client.delete(f"/api/diary/{entry_id}", headers=second_user_headers)
    assert del_resp.status_code == 403
    assert del_resp.json()["message"] == "Unauthorized"


def test_get_nonexistent_entry_404(client, auth_headers):
    fake_uuid = str(uuid.uuid4())
    response = client.get(f"/api/diary/{fake_uuid}", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["message"] == "Entry not found"


def test_create_entry_invalid_data(client, auth_headers):
    # Invalid date and empty title
    response = client.post(
        "/api/diary",
        json={"title": "", "content": "content", "entry_date": "not-a-date"},
        headers=auth_headers
    )
    assert response.status_code == 422
