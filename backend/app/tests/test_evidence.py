import io
import json
from unittest.mock import patch

import fitz  # PyMuPDF
from docx import Document as DocxDocument
from PIL import Image, ImageDraw

from app.tests.test_intake import FakeProvider


def _register_and_login(client, email="evidenceuser@example.com", password="strongpassword123"):
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    login_response = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _create_case(client, headers, title="Deposit not returned", description="My landlord has not returned my deposit."):
    response = client.post("/api/v1/cases", json={"title": title, "description": description}, headers=headers)
    return response.json()


def _make_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _make_docx_bytes(paragraphs: list[str]) -> bytes:
    doc = DocxDocument()
    for p in paragraphs:
        doc.add_paragraph(p)
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def _make_image_bytes(text: str) -> bytes:
    image = Image.new("RGB", (400, 100), color="white")
    draw = ImageDraw.Draw(image)
    draw.text((10, 40), text, fill="black")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _fake_evidence_response(category: str, summary: str, confidence: float = 0.85) -> str:
    return json.dumps({"document_category": category, "ai_summary": summary, "confidence": confidence})


def test_upload_pdf_extracts_text_and_classifies(client):
    headers = _register_and_login(client)
    case = _create_case(client, headers)

    pdf_bytes = _make_pdf_bytes("RENTAL AGREEMENT between Landlord and Tenant, deposit Rs 20000")
    fake_provider = FakeProvider(
        [_fake_evidence_response("rental_agreement", "This is a rental agreement mentioning a deposit of Rs 20000.")]
    )

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(
            f"/api/v1/cases/{case['id']}/evidence",
            files={"file": ("agreement.pdf", pdf_bytes, "application/pdf")},
            headers=headers,
        )

    assert response.status_code == 201
    data = response.json()
    assert data["file_type"] == "pdf"
    assert data["analysis"]["document_category"] == "rental_agreement"
    assert "deposit" in data["analysis"]["ai_summary"].lower() or "deposit" in data["analysis"]["document_category"]


def test_upload_docx_extracts_text(client):
    headers = _register_and_login(client, email="docxuser@example.com")
    case = _create_case(client, headers)

    docx_bytes = _make_docx_bytes(["Employment Appointment Letter", "Salary: 40000 per month"])
    fake_provider = FakeProvider(
        [_fake_evidence_response("appointment_letter", "An appointment letter stating a salary of 40000 per month.")]
    )

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(
            f"/api/v1/cases/{case['id']}/evidence",
            files={
                "file": (
                    "letter.docx",
                    docx_bytes,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
            headers=headers,
        )

    assert response.status_code == 201
    assert response.json()["analysis"]["document_category"] == "appointment_letter"


def test_upload_image_runs_real_ocr(client):
    """Uses the actual Tesseract binary — no mocking the OCR step itself."""
    headers = _register_and_login(client, email="imageuser@example.com")
    case = _create_case(client, headers)

    image_bytes = _make_image_bytes("HELLO WORLD")
    fake_provider = FakeProvider([_fake_evidence_response("other", "A screenshot containing the text HELLO WORLD.")])

    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        response = client.post(
            f"/api/v1/cases/{case['id']}/evidence",
            files={"file": ("screenshot.png", image_bytes, "image/png")},
            headers=headers,
        )

    assert response.status_code == 201
    # Confirm OCR actually ran by checking the prompt the agent received included the text.
    sent_prompt = fake_provider.calls[0][1]["content"]
    assert "HELLO" in sent_prompt.upper()


def test_upload_rejects_disallowed_file_type(client):
    headers = _register_and_login(client, email="badtypeuser@example.com")
    case = _create_case(client, headers)

    response = client.post(
        f"/api/v1/cases/{case['id']}/evidence",
        files={"file": ("malware.exe", b"not a real exe", "application/octet-stream")},
        headers=headers,
    )
    assert response.status_code == 415


def test_upload_rejects_mismatched_content(client):
    headers = _register_and_login(client, email="mismatcheduser@example.com")
    case = _create_case(client, headers)

    # .pdf extension but content doesn't start with %PDF
    response = client.post(
        f"/api/v1/cases/{case['id']}/evidence",
        files={"file": ("fake.pdf", b"this is just plain text, not a pdf", "application/pdf")},
        headers=headers,
    )
    assert response.status_code == 415


def test_evidence_checklist_reflects_uploaded_documents(client, db_session):
    from app.models.category import Category, Subcategory

    rental = Category(name="Rental")
    db_session.add(rental)
    db_session.flush()
    db_session.add(Subcategory(category_id=rental.id, name="Deposit not returned"))
    db_session.commit()

    headers = _register_and_login(client, email="checklistuser@example.com")
    case = _create_case(client, headers)

    # Classify the case first so the checklist knows which category to use.
    classify_provider = FakeProvider(
        [
            json.dumps(
                {
                    "category_name": "Rental",
                    "subcategory_name": "Deposit not returned",
                    "confidence": 0.9,
                    "rationale": "Deposit dispute with landlord.",
                }
            )
        ]
    )
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=classify_provider):
        client.post(f"/api/v1/cases/{case['id']}/classify", headers=headers)

    # Before uploading anything, the full rental checklist should be missing.
    checklist_response = client.get(f"/api/v1/cases/{case['id']}/evidence/checklist", headers=headers)
    missing_keys_before = {item["key"] for item in checklist_response.json()["missing"]}
    assert "rental_agreement" in missing_keys_before

    # Upload a document classified as the rental agreement.
    pdf_bytes = _make_pdf_bytes("Rental agreement text")
    upload_provider = FakeProvider([_fake_evidence_response("rental_agreement", "A rental agreement.")])
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=upload_provider):
        client.post(
            f"/api/v1/cases/{case['id']}/evidence",
            files={"file": ("agreement.pdf", pdf_bytes, "application/pdf")},
            headers=headers,
        )

    checklist_after = client.get(f"/api/v1/cases/{case['id']}/evidence/checklist", headers=headers).json()
    missing_keys_after = {item["key"] for item in checklist_after["missing"]}
    covered_keys_after = {item["key"] for item in checklist_after["covered"]}
    assert "rental_agreement" not in missing_keys_after
    assert "rental_agreement" in covered_keys_after


def test_delete_evidence_removes_document_and_file(client):
    headers = _register_and_login(client, email="deleteevidenceuser@example.com")
    case = _create_case(client, headers)

    pdf_bytes = _make_pdf_bytes("Some evidence")
    fake_provider = FakeProvider([_fake_evidence_response("other", "Generic supporting document.")])
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=fake_provider):
        upload_response = client.post(
            f"/api/v1/cases/{case['id']}/evidence",
            files={"file": ("evidence.pdf", pdf_bytes, "application/pdf")},
            headers=headers,
        )
    document_id = upload_response.json()["id"]

    delete_response = client.delete(f"/api/v1/cases/{case['id']}/evidence/{document_id}", headers=headers)
    assert delete_response.status_code == 204

    list_response = client.get(f"/api/v1/cases/{case['id']}/evidence", headers=headers)
    assert list_response.json() == []


def test_classify_case_reanalyzes_existing_evidence(client, db_session):
    """
    Regression test for: a document uploaded BEFORE classification gets a
    generic category (e.g. "communication_record"), then after the case is
    classified it should be re-analyzed against the now-known category's
    specific checklist (e.g. "scam_message_screenshot" for Cyber).
    """
    from app.models.category import Category, Subcategory

    cyber = Category(name="Cyber")
    db_session.add(cyber)
    db_session.flush()
    db_session.add(Subcategory(category_id=cyber.id, name="UPI fraud"))
    db_session.commit()

    headers = _register_and_login(client, email="reanalyzeuser@example.com")
    case = _create_case(client, headers, title="PG scam", description="Sent money to a fake PG listing.")

    # Upload BEFORE classification — case category is unknown, so the agent
    # picks a generic category from the full union list.
    pdf_bytes = _make_pdf_bytes_for_reanalysis("chat screenshot text")
    upload_provider = FakeProvider(
        [json.dumps({"document_category": "communication_record", "ai_summary": "A chat record.", "confidence": 0.7})]
    )
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=upload_provider):
        upload_response = client.post(
            f"/api/v1/cases/{case['id']}/evidence",
            files={"file": ("chat.pdf", pdf_bytes, "application/pdf")},
            headers=headers,
        )
    assert upload_response.json()["analysis"]["document_category"] == "communication_record"

    # Now classify — this should trigger re-analysis of the existing document
    # against the Cyber-specific checklist.
    classify_provider = FakeProvider(
        [
            json.dumps(
                {
                    "category_name": "Cyber",
                    "subcategory_name": "UPI fraud",
                    "confidence": 0.88,
                    "rationale": "Describes a fraudulent payment for a fake rental listing.",
                }
            ),
            json.dumps(
                {
                    "document_category": "scam_message_screenshot",
                    "ai_summary": "A chat screenshot related to the scam.",
                    "confidence": 0.8,
                }
            ),
        ]
    )
    with patch("app.services.ai.orchestrator.get_llm_provider", return_value=classify_provider):
        client.post(f"/api/v1/cases/{case['id']}/classify", headers=headers)

    evidence_response = client.get(f"/api/v1/cases/{case['id']}/evidence", headers=headers)
    assert evidence_response.json()[0]["analysis"]["document_category"] == "scam_message_screenshot"

    checklist_response = client.get(f"/api/v1/cases/{case['id']}/evidence/checklist", headers=headers)
    covered_keys = {item["key"] for item in checklist_response.json()["covered"]}
    assert "scam_message_screenshot" in covered_keys


def _make_pdf_bytes_for_reanalysis(text: str) -> bytes:
    return _make_pdf_bytes(text)


def test_cannot_access_evidence_for_another_users_case(client):
    headers_a = _register_and_login(client, email="evidenceownera@example.com")
    headers_b = _register_and_login(client, email="evidenceownerb@example.com")
    case = _create_case(client, headers_a)

    response = client.get(f"/api/v1/cases/{case['id']}/evidence", headers=headers_b)
    assert response.status_code == 403
