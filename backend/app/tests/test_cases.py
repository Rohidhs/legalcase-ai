def _register_and_login(client, email="caseuser@example.com", password="strongpassword123"):
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    login_response = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_and_get_case(client):
    headers = _register_and_login(client)

    create_response = client.post(
        "/api/v1/cases",
        json={
            "title": "Salary not paid for 2 months",
            "description": "My employer has not paid my salary for the last two months.",
            "urgency": "high",
        },
        headers=headers,
    )
    assert create_response.status_code == 201
    case = create_response.json()
    assert case["title"] == "Salary not paid for 2 months"
    assert case["status"] == "intake"

    get_response = client.get(f"/api/v1/cases/{case['id']}", headers=headers)
    assert get_response.status_code == 200
    assert get_response.json()["id"] == case["id"]


def test_list_cases_only_returns_own_cases(client):
    headers_a = _register_and_login(client, email="usera@example.com")
    headers_b = _register_and_login(client, email="userb@example.com")

    client.post(
        "/api/v1/cases",
        json={"title": "User A case", "description": "Some description here for user A."},
        headers=headers_a,
    )

    response_b = client.get("/api/v1/cases", headers=headers_b)
    assert response_b.status_code == 200
    assert response_b.json() == []

    response_a = client.get("/api/v1/cases", headers=headers_a)
    assert len(response_a.json()) == 1


def test_cannot_access_another_users_case(client):
    headers_a = _register_and_login(client, email="ownera@example.com")
    headers_b = _register_and_login(client, email="ownerb@example.com")

    create_response = client.post(
        "/api/v1/cases",
        json={"title": "Private case", "description": "This case belongs only to user A."},
        headers=headers_a,
    )
    case_id = create_response.json()["id"]

    response = client.get(f"/api/v1/cases/{case_id}", headers=headers_b)
    assert response.status_code == 403


def test_update_case(client):
    headers = _register_and_login(client, email="updater@example.com")
    create_response = client.post(
        "/api/v1/cases",
        json={"title": "Initial title", "description": "Initial description text here."},
        headers=headers,
    )
    case_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/cases/{case_id}",
        json={"status": "classified"},
        headers=headers,
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "classified"


def test_delete_case(client):
    headers = _register_and_login(client, email="deleter@example.com")
    create_response = client.post(
        "/api/v1/cases",
        json={"title": "Case to delete", "description": "This case will be deleted shortly."},
        headers=headers,
    )
    case_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/v1/cases/{case_id}", headers=headers)
    assert delete_response.status_code == 204

    get_response = client.get(f"/api/v1/cases/{case_id}", headers=headers)
    assert get_response.status_code == 404
