import json
from unittest.mock import patch

from app.services.ai.provider import LLMProvider


class FakeProvider(LLMProvider):
    """Returns pre-scripted JSON responses instead of calling a real LLM API."""

    def __init__(self, scripted_responses: list[str]):
        self._responses = scripted_responses
        self.calls: list[list[dict]] = []

    def complete(self, messages, temperature=0.2, max_tokens=1024) -> str:
        self.calls.append(messages)
        return self._responses.pop(0)


def _register_and_login(client, email="intakeuser@example.com", password="strongpassword123"):
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    login_response = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _create_case(client, headers, title="Salary not paid", description="My employer has not paid my salary."):
    response = client.post("/api/v1/cases", json={"title": title, "description": description}, headers=headers)
    return response.json()


def test_intake_message_extracts_facts_and_asks_question(client):
    headers = _register_and_login(client)
    case = _create_case(client, headers)

    fake_reply = json.dumps(
        {
            "extracted_facts": {"employer_name": "Acme Corp"},
            "reply": "How many months of salary are unpaid?",
            "is_complete": False,
        }
    )
    fake_provider = FakeProvider([fake_reply])

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(
            f"/api/v1/cases/{case['id']}/intake/message",
            json={"message": "My employer is Acme Corp.", "history": []},
            headers=headers,
        )

    assert response.status_code == 200
    data = response.json()
    assert data["extracted_facts"] == {"employer_name": "Acme Corp"}
    assert data["is_complete"] is False
    assert "months" in data["reply"].lower()

    facts_response = client.get(f"/api/v1/cases/{case['id']}/facts", headers=headers)
    assert facts_response.status_code == 200
    facts = facts_response.json()
    assert len(facts) == 1
    assert facts[0]["fact_key"] == "employer_name"
    assert facts[0]["fact_value"] == "Acme Corp"


def test_intake_message_retries_once_on_malformed_json(client):
    headers = _register_and_login(client, email="retryuser@example.com")
    case = _create_case(client, headers)

    # First response is garbage (no valid JSON); second response is a clean retry.
    bad_response = "Sure! Here's the info you wanted: amount is 20000 rupees."
    good_response = json.dumps(
        {
            "extracted_facts": {"salary_amount_due": "20000"},
            "reply": "Got it — ₹20,000 owed. Anything else to add?",
            "is_complete": False,
        }
    )
    fake_provider = FakeProvider([bad_response, good_response])

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(
            f"/api/v1/cases/{case['id']}/intake/message",
            json={"message": "20000", "history": []},
            headers=headers,
        )

    assert response.status_code == 200
    data = response.json()
    assert data["extracted_facts"] == {"salary_amount_due": "20000"}
    assert len(fake_provider.calls) == 2  # confirms the retry actually happened


def test_intake_message_returns_clean_error_after_two_bad_responses(client):
    headers = _register_and_login(client, email="doublebaduser@example.com")
    case = _create_case(client, headers)

    fake_provider = FakeProvider(["not json at all", "still not json"])

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(
            f"/api/v1/cases/{case['id']}/intake/message",
            json={"message": "20000", "history": []},
            headers=headers,
        )

    assert response.status_code == 502
    assert "detail" in response.json()


def test_intake_message_completion_advances_case_status(client):
    headers = _register_and_login(client, email="completeuser@example.com")
    case = _create_case(client, headers)
    assert case["status"] == "intake"

    fake_reply = json.dumps(
        {
            "extracted_facts": {"salary_amount_due": "40000"},
            "reply": "Thanks, that's everything I need for now.",
            "is_complete": True,
        }
    )
    fake_provider = FakeProvider([fake_reply])

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(
            f"/api/v1/cases/{case['id']}/intake/message",
            json={"message": "It's 40000 rupees owed.", "history": []},
            headers=headers,
        )
    assert response.status_code == 200
    assert response.json()["is_complete"] is True

    case_response = client.get(f"/api/v1/cases/{case['id']}", headers=headers)
    assert case_response.json()["status"] == "classified"


def test_classify_case_matches_seeded_taxonomy(client, db_session):
    from app.models.category import Category, Subcategory

    employment = Category(name="Employment")
    db_session.add(employment)
    db_session.flush()
    db_session.add(Subcategory(category_id=employment.id, name="Unpaid salary"))
    db_session.commit()

    headers = _register_and_login(client, email="classifyuser@example.com")
    case = _create_case(client, headers)

    fake_reply = json.dumps(
        {
            "category_name": "Employment",
            "subcategory_name": "Unpaid salary",
            "confidence": 0.91,
            "rationale": "The user describes an employer withholding salary payments.",
        }
    )
    fake_provider = FakeProvider([fake_reply])

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(f"/api/v1/cases/{case['id']}/classify", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data["classification_confidence"] == 0.91
    assert data["status"] == "classified"
    assert data["category_id"] == employment.id


def test_classify_case_rejects_unknown_category(client, db_session):
    headers = _register_and_login(client, email="unknownuser@example.com")
    case = _create_case(client, headers)

    fake_reply = json.dumps(
        {
            "category_name": "Something Made Up",
            "subcategory_name": "Not real",
            "confidence": 0.5,
            "rationale": "n/a",
        }
    )
    fake_provider = FakeProvider([fake_reply])

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(f"/api/v1/cases/{case['id']}/classify", headers=headers)

    assert response.status_code == 409
