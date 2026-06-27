def _register_and_login(client, email="catuser@example.com", password="strongpassword123"):
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    login_response = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_list_categories_includes_subcategories(client, db_session):
    from app.models.category import Category, Subcategory

    cat = Category(name="Rental")
    db_session.add(cat)
    db_session.flush()
    db_session.add(Subcategory(category_id=cat.id, name="Deposit not returned"))
    db_session.commit()

    headers = _register_and_login(client)
    response = client.get("/api/v1/categories", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert any(c["name"] == "Rental" and c["subcategories"][0]["name"] == "Deposit not returned" for c in data)
