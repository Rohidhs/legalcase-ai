import uuid

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.core.logging import get_logger
from app.db.session import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas.document import ChecklistItem, DocumentRead, EvidenceChecklistResponse
from app.services.ai.orchestrator import CaseOrchestrator
from app.services.case_service import get_owned_case_or_404
from app.services.evidence_checklist import compute_missing, get_checklist
from app.services.file_storage import delete_upload, save_upload
from app.services.ocr.pipeline import extract_text
from app.services.timeline_service import add_timeline_event
from app.utils.exceptions import NotFoundError
from app.utils.file_validation import validate_upload

router = APIRouter(prefix="/cases/{case_id}/evidence", tags=["evidence"])
logger = get_logger(__name__)


def _get_document_or_404(case_id: uuid.UUID, document_id: uuid.UUID, db: Session) -> Document:
    document = db.scalar(
        select(Document).where(Document.id == document_id, Document.case_id == case_id)
    )
    if document is None:
        raise NotFoundError(detail="Document not found")
    return document


@router.post("", response_model=DocumentRead, status_code=201)
async def upload_evidence(
    case_id: uuid.UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    content = await file.read()
    extension = validate_upload(file, content)

    stored_name, file_path = save_upload(case.id, file.filename or stored_name_fallback(extension), content)

    document = Document(
        case_id=case.id,
        file_name=file.filename or stored_name,
        file_path=file_path,
        file_type=extension,
        file_size_bytes=len(content),
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    extracted_text = extract_text(extension, content)
    orchestrator = CaseOrchestrator(db)
    try:
        orchestrator.run_evidence_analysis(case, document, extracted_text)
    except Exception as exc:
        # The file is already saved at this point — a failed analysis shouldn't
        # lose the upload. The user can see it un-analyzed and we log it for
        # debugging; a manual re-analyze endpoint can be added later if this
        # turns out to happen often in practice.
        logger.error("Evidence analysis failed for document %s: %s", document.id, exc)

    db.refresh(document)

    add_timeline_event(
        db,
        case_id=case.id,
        description=f"Uploaded {document.file_name}",
        event_type="upload",
        created_by="ai",
    )
    return document


def stored_name_fallback(extension: str) -> str:
    return f"upload.{extension}"


@router.get("", response_model=list[DocumentRead])
def list_evidence(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    stmt = (
        select(Document)
        .where(Document.case_id == case.id)
        .options(selectinload(Document.analysis))
        .order_by(Document.uploaded_at.desc())
    )
    return db.scalars(stmt).all()


@router.get("/checklist", response_model=EvidenceChecklistResponse)
def get_evidence_checklist(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    category_name = case.category.name if case.category else None

    stmt = select(Document).where(Document.case_id == case.id).options(selectinload(Document.analysis))
    documents = db.scalars(stmt).all()
    found_categories = {
        doc.analysis.document_category
        for doc in documents
        if doc.analysis and doc.analysis.document_category and doc.analysis.document_category != "other"
    }

    missing = compute_missing(category_name, found_categories)
    full_checklist = get_checklist(category_name)
    covered = [
        {"key": key, "label": label} for key, label in full_checklist if key in found_categories
    ]

    return EvidenceChecklistResponse(
        missing=[ChecklistItem(**item) for item in missing],
        covered=[ChecklistItem(**item) for item in covered],
    )


@router.delete("/{document_id}", status_code=204)
def delete_evidence(
    case_id: uuid.UUID,
    document_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    document = _get_document_or_404(case.id, document_id, db)
    delete_upload(document.file_path)
    db.delete(document)
    db.commit()
    return None
