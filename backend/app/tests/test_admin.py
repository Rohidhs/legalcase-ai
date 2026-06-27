from app.models.user import User


def _register_and_login(client, email="adminuser@example.com", password="strongpassword123"):
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    login_response = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _make_admin(db_session, email):
    user = db_session.query(User).filter(User.email == email).first()
    user.role = "admin"
    db_session.commit()


def test_regular_user_cannot_access_admin_endpoints(client):
    headers = _register_and_login(client, email="notadmin@example.com")
    response = client.get("/api/v1/admin/users", headers=headers)
    assert response.status_code == 403


def test_admin_can_list_users(client, db_session):
    headers = _register_and_login(client, email="realadmin@example.com")
    _make_admin(db_session, "realadmin@example.com")

    response = client.get("/api/v1/admin/users", headers=headers)
    assert response.status_code == 200
    assert any(u["email"] == "realadmin@example.com" for u in response.json())


def test_admin_can_deactivate_a_user(client, db_session):
    other_headers = _register_and_login(client, email="targetuser@example.com")
    admin_headers = _register_and_login(client, email="deactivateadmin@example.com")
    _make_admin(db_session, "deactivateadmin@example.com")

    target = db_session.query(User).filter(User.email == "targetuser@example.com").first()
    response = client.patch(
        f"/api/v1/admin/users/{target.id}", json={"is_active": False}, headers=admin_headers
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False

    # The deactivated user's existing token should now be rejected.
    me_response = client.get("/api/v1/auth/me", headers=other_headers)
    assert me_response.status_code == 401


def test_admin_can_view_all_cases_across_users(client, db_session):
    headers_a = _register_and_login(client, email="caseownera2@example.com")
    client.post("/api/v1/cases", json={"title": "Case from user A", "description": "Some issue here."}, headers=headers_a)

    admin_headers = _register_and_login(client, email="caseviewadmin@example.com")
    _make_admin(db_session, "caseviewadmin@example.com")

    response = client.get("/api/v1/admin/cases", headers=admin_headers)
    assert response.status_code == 200
    assert any(c["owner_email"] == "caseownera2@example.com" for c in response.json())


def test_admin_can_manage_categories(client, db_session):
    admin_headers = _register_and_login(client, email="categoryadmin@example.com")
    _make_admin(db_session, "categoryadmin@example.com")

    create_response = client.post(
        "/api/v1/admin/categories", json={"name": "Healthcare"}, headers=admin_headers
    )
    assert create_response.status_code == 201
    category = create_response.json()

    sub_response = client.post(
        f"/api/v1/admin/categories/{category['id']}/subcategories",
        json={"name": "Billing dispute"},
        headers=admin_headers,
    )
    assert sub_response.status_code == 201
    assert sub_response.json()["subcategories"][0]["name"] == "Billing dispute"

    delete_response = client.delete(f"/api/v1/admin/categories/{category['id']}", headers=admin_headers)
    assert delete_response.status_code == 204


def test_admin_cannot_create_duplicate_category(client, db_session):
    admin_headers = _register_and_login(client, email="dupcategoryadmin@example.com")
    _make_admin(db_session, "dupcategoryadmin@example.com")

    client.post("/api/v1/admin/categories", json={"name": "Insurance"}, headers=admin_headers)
    response = client.post("/api/v1/admin/categories", json={"name": "Insurance"}, headers=admin_headers)
    assert response.status_code == 409


def test_admin_analytics_reflects_case_data(client, db_session):
    import uuid as uuid_module

    from app.models.category import Category
    from app.models.case import Case

    cat = Category(name="Consumer")
    db_session.add(cat)
    db_session.commit()

    headers = _register_and_login(client, email="analyticsuser@example.com")
    case_response = client.post(
        "/api/v1/cases", json={"title": "Refund dispute", "description": "Product was damaged."}, headers=headers
    )
    case_id = case_response.json()["id"]

    case = db_session.get(Case, uuid_module.UUID(case_id))
    case.category_id = cat.id
    db_session.commit()

    admin_headers = _register_and_login(client, email="analyticsadmin@example.com")
    _make_admin(db_session, "analyticsadmin@example.com")

    response = client.get("/api/v1/admin/analytics", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_cases"] >= 1
    assert data["cases_by_category"].get("Consumer") == 1
    assert data["most_common_category"] == "Consumer"
