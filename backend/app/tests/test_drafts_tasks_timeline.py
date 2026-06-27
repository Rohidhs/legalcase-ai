import json
from unittest.mock import patch

from app.tests.test_intake import FakeProvider


def _register_and_login(client, email="phase4user@example.com", password="strongpassword123"):
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    login_response = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _create_case(client, headers, title="Deposit not returned", description="Landlord won't return my deposit."):
    response = client.post("/api/v1/cases", json={"title": title, "description": description}, headers=headers)
    return response.json()


def test_generate_complaint_letter_draft(client):
    headers = _register_and_login(client)
    case = _create_case(client, headers)

    fake_provider = FakeProvider(["Subject: Refund of Security Deposit\n\nDear Sir/Madam, ..."])
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(
            f"/api/v1/cases/{case['id']}/drafts", json={"draft_type": "complaint_letter"}, headers=headers
        )

    assert response.status_code == 201
    data = response.json()
    assert data["draft_type"] == "complaint_letter"
    assert data["version"] == 1
    assert "Refund of Security Deposit" in data["content"]


def test_regenerating_draft_increments_version(client):
    headers = _register_and_login(client, email="versionuser@example.com")
    case = _create_case(client, headers)

    fake_provider_1 = FakeProvider(["First draft content."])
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider_1):
        first = client.post(
            f"/api/v1/cases/{case['id']}/drafts", json={"draft_type": "email"}, headers=headers
        ).json()
    assert first["version"] == 1

    fake_provider_2 = FakeProvider(["Second, regenerated draft content."])
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider_2):
        second = client.post(
            f"/api/v1/cases/{case['id']}/drafts", json={"draft_type": "email"}, headers=headers
        ).json()
    assert second["version"] == 2


def test_user_can_edit_a_draft(client):
    headers = _register_and_login(client, email="editor@example.com")
    case = _create_case(client, headers)

    fake_provider = FakeProvider(["Original AI-generated content."])
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        draft = client.post(
            f"/api/v1/cases/{case['id']}/drafts", json={"draft_type": "chronology"}, headers=headers
        ).json()

    update_response = client.patch(
        f"/api/v1/cases/{case['id']}/drafts/{draft['id']}",
        json={"content": "User-edited content."},
        headers=headers,
    )
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["content"] == "User-edited content."
    assert updated["is_user_edited"] is True


def test_rejects_unknown_draft_type(client):
    headers = _register_and_login(client, email="badtypeuser@example.com")
    case = _create_case(client, headers)

    response = client.post(
        f"/api/v1/cases/{case['id']}/drafts", json={"draft_type": "not_a_real_type"}, headers=headers
    )
    assert response.status_code == 422  # Pydantic pattern validation rejects it before it reaches the agent


def test_generate_procedure_guidance(client):
    headers = _register_and_login(client, email="guidanceuser@example.com")
    case = _create_case(client, headers)

    fake_provider = FakeProvider(["Suggested next steps (in order)\n1. Send a written request..."])
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(f"/api/v1/cases/{case['id']}/drafts/procedure-guidance", headers=headers)

    assert response.status_code == 201
    assert response.json()["draft_type"] == "procedure_guidance"


def test_generate_tasks_seeds_followup_and_evidence_tasks(client, db_session):
    from app.models.category import Category, Subcategory

    rental = Category(name="Rental")
    db_session.add(rental)
    db_session.flush()
    db_session.add(Subcategory(category_id=rental.id, name="Deposit not returned"))
    db_session.commit()

    headers = _register_and_login(client, email="taskgenuser@example.com")
    case = _create_case(client, headers)

    classify_provider = FakeProvider(
        [
            json.dumps(
                {
                    "category_name": "Rental",
                    "subcategory_name": "Deposit not returned",
                    "confidence": 0.9,
                    "rationale": "Deposit dispute.",
                }
            )
        ]
    )
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=classify_provider):
        client.post(f"/api/v1/cases/{case['id']}/classify", headers=headers)

    response = client.post(f"/api/v1/cases/{case['id']}/tasks/generate", headers=headers)
    assert response.status_code == 201
    tasks = response.json()
    titles = {t["title"] for t in tasks}
    assert any("Collect:" in t for t in titles)
    assert any("Follow up" in t for t in titles)
    assert all(t["source"] == "ai_generated" for t in tasks)


def test_generate_tasks_does_not_duplicate_on_second_call(client):
    headers = _register_and_login(client, email="noduplicateuser@example.com")
    case = _create_case(client, headers)

    first = client.post(f"/api/v1/cases/{case['id']}/tasks/generate", headers=headers).json()
    second = client.post(f"/api/v1/cases/{case['id']}/tasks/generate", headers=headers).json()
    assert len(second) == 0  # everything from `first` already exists, so nothing new is added

    all_tasks = client.get(f"/api/v1/cases/{case['id']}/tasks", headers=headers).json()
    assert len(all_tasks) == len(first)


def test_manual_task_crud(client):
    headers = _register_and_login(client, email="manualtaskuser@example.com")
    case = _create_case(client, headers)

    create_response = client.post(
        f"/api/v1/cases/{case['id']}/tasks", json={"title": "Call the landlord"}, headers=headers
    )
    assert create_response.status_code == 201
    task = create_response.json()
    assert task["source"] == "manual"

    update_response = client.patch(
        f"/api/v1/cases/{case['id']}/tasks/{task['id']}", json={"is_done": True}, headers=headers
    )
    assert update_response.json()["is_done"] is True

    delete_response = client.delete(f"/api/v1/cases/{case['id']}/tasks/{task['id']}", headers=headers)
    assert delete_response.status_code == 204

    remaining = client.get(f"/api/v1/cases/{case['id']}/tasks", headers=headers).json()
    assert remaining == []


def test_timeline_auto_logs_incident_date_and_classification(client, db_session):
    from app.models.category import Category, Subcategory

    employment = Category(name="Employment")
    db_session.add(employment)
    db_session.flush()
    db_session.add(Subcategory(category_id=employment.id, name="Unpaid salary"))
    db_session.commit()

    headers = _register_and_login(client, email="timelineuser@example.com")
    case_response = client.post(
        "/api/v1/cases",
        json={
            "title": "Salary unpaid",
            "description": "My employer has not paid me.",
            "incident_date": "2026-01-15",
        },
        headers=headers,
    )
    case = case_response.json()

    timeline_after_create = client.get(f"/api/v1/cases/{case['id']}/timeline", headers=headers).json()
    assert any(e["event_type"] == "incident" for e in timeline_after_create)

    classify_provider = FakeProvider(
        [
            json.dumps(
                {
                    "category_name": "Employment",
                    "subcategory_name": "Unpaid salary",
                    "confidence": 0.9,
                    "rationale": "Salary withheld by employer.",
                }
            )
        ]
    )
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=classify_provider):
        client.post(f"/api/v1/cases/{case['id']}/classify", headers=headers)

    timeline_after_classify = client.get(f"/api/v1/cases/{case['id']}/timeline", headers=headers).json()
    assert any(e["event_type"] == "classification" for e in timeline_after_classify)


def test_manual_timeline_event_crud(client):
    headers = _register_and_login(client, email="manualtimelineuser@example.com")
    case = _create_case(client, headers)

    create_response = client.post(
        f"/api/v1/cases/{case['id']}/timeline",
        json={"event_date": "2026-02-01", "description": "Sent a reminder email"},
        headers=headers,
    )
    assert create_response.status_code == 201
    event = create_response.json()
    assert event["created_by"] == "user"

    delete_response = client.delete(f"/api/v1/cases/{case['id']}/timeline/{event['id']}", headers=headers)
    assert delete_response.status_code == 204


def test_case_summary_aggregates_everything(client):
    headers = _register_and_login(client, email="summaryuser@example.com")
    case = _create_case(client, headers)

    client.post(f"/api/v1/cases/{case['id']}/tasks", json={"title": "Do a thing"}, headers=headers)

    fake_provider = FakeProvider(["A drafted complaint letter."])
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        client.post(f"/api/v1/cases/{case['id']}/drafts", json={"draft_type": "complaint_letter"}, headers=headers)

    response = client.get(f"/api/v1/cases/{case['id']}/summary", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["case"]["id"] == case["id"]
    assert len(data["tasks"]) == 1
    assert len(data["drafts"]) == 1
    assert len(data["timeline"]) >= 1  # at least the draft_generated event


def test_cannot_access_another_users_drafts(client):
    headers_a = _register_and_login(client, email="draftownera@example.com")
    headers_b = _register_and_login(client, email="draftownerb@example.com")
    case = _create_case(client, headers_a)

    response = client.get(f"/api/v1/cases/{case['id']}/drafts", headers=headers_b)
    assert response.status_code == 403
