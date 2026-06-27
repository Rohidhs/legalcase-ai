import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.complaint_draft import ComplaintDraft
from app.models.user import User
from app.schemas.draft import ComplaintDraftRead, DraftGenerateRequest, DraftUpdateRequest
from app.services.ai.orchestrator import CaseOrchestrator
from app.services.case_service import get_owned_case_or_404
from app.services.timeline_service import add_timeline_event
from app.utils.exceptions import NotFoundError

router = APIRouter(prefix="/cases/{case_id}/drafts", tags=["drafts"])

DRAFT_TYPE_LABELS = {
    "complaint_letter": "complaint letter",
    "email": "complaint email",
    "legal_notice": "legal notice draft",
    "evidence_summary": "evidence summary",
    "chronology": "chronology",
}


@router.post("", response_model=ComplaintDraftRead, status_code=201)
def generate_draft(
    case_id: uuid.UUID,
    payload: DraftGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    orchestrator = CaseOrchestrator(db)
    draft = orchestrator.run_drafting(case, payload.draft_type)

    add_timeline_event(
        db,
        case_id=case.id,
        description=f"Generated {DRAFT_TYPE_LABELS.get(payload.draft_type, payload.draft_type)} (v{draft.version})",
        event_type="draft_generated",
        created_by="ai",
    )
    return draft


@router.get("", response_model=list[ComplaintDraftRead])
def list_drafts(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    stmt = select(ComplaintDraft).where(ComplaintDraft.case_id == case.id).order_by(ComplaintDraft.created_at.desc())
    return db.scalars(stmt).all()


@router.patch("/{draft_id}", response_model=ComplaintDraftRead)
def update_draft(
    case_id: uuid.UUID,
    draft_id: uuid.UUID,
    payload: DraftUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    draft = db.scalar(select(ComplaintDraft).where(ComplaintDraft.id == draft_id, ComplaintDraft.case_id == case.id))
    if draft is None:
        raise NotFoundError(detail="Draft not found")

    draft.content = payload.content
    draft.is_user_edited = True
    db.commit()
    db.refresh(draft)
    return draft


@router.post("/procedure-guidance", response_model=ComplaintDraftRead, status_code=201)
def generate_procedure_guidance(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    orchestrator = CaseOrchestrator(db)
    draft = orchestrator.run_procedure_guidance(case)
    return draft
