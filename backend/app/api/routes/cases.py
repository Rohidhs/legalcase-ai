import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.case import Case
from app.models.case_fact import CaseFact
from app.models.case_task import CaseTask
from app.models.case_timeline import CaseTimeline
from app.models.complaint_draft import ComplaintDraft
from app.models.document import Document
from app.models.user import User
from app.schemas.case import CaseCreate, CaseListItem, CaseRead, CaseUpdate
from app.schemas.summary import CaseSummary
from app.services.case_service import get_owned_case_or_404
from app.services.timeline_service import add_timeline_event

router = APIRouter(prefix="/cases", tags=["cases"])


@router.post("", response_model=CaseRead, status_code=201)
def create_case(
    payload: CaseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = Case(user_id=current_user.id, **payload.model_dump())
    db.add(case)
    db.commit()
    db.refresh(case)

    if case.incident_date:
        add_timeline_event(
            db,
            case_id=case.id,
            description="Incident occurred",
            event_type="incident",
            event_date=case.incident_date,
            created_by="ai",
        )
    return case


@router.get("", response_model=list[CaseListItem])
def list_cases(
    status_filter: str | None = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(Case).where(Case.user_id == current_user.id)
    if status_filter:
        stmt = stmt.where(Case.status == status_filter)
    stmt = stmt.order_by(Case.updated_at.desc())
    return db.scalars(stmt).all()


@router.get("/{case_id}", response_model=CaseRead)
def get_case(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_owned_case_or_404(case_id, current_user, db)


@router.patch("/{case_id}", response_model=CaseRead)
def update_case(
    case_id: uuid.UUID,
    payload: CaseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(case, field, value)
    db.commit()
    db.refresh(case)
    return case


@router.delete("/{case_id}", status_code=204)
def delete_case(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    db.delete(case)
    db.commit()
    return None


@router.get("/{case_id}/summary", response_model=CaseSummary)
def get_case_summary(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    A deterministic aggregation of everything already generated for this case
    — not a new agent call. The Case Summary "agent" described in the
    architecture doc doesn't actually need to generate anything new here:
    all the underlying content (facts, evidence, drafts, tasks, timeline) was
    already produced by other agents, so re-summarizing it with another LLM
    call would risk subtly contradicting what's already on record, for no
    benefit over just assembling it. This endpoint is also what a future
    print/export view (mentioned in the project brief) would read from.
    """
    case = get_owned_case_or_404(case_id, current_user, db)

    facts = db.scalars(select(CaseFact).where(CaseFact.case_id == case.id).order_by(CaseFact.created_at)).all()
    documents = db.scalars(
        select(Document).where(Document.case_id == case.id).order_by(Document.uploaded_at)
    ).all()
    drafts = db.scalars(
        select(ComplaintDraft).where(ComplaintDraft.case_id == case.id).order_by(ComplaintDraft.created_at.desc())
    ).all()
    tasks = db.scalars(select(CaseTask).where(CaseTask.case_id == case.id).order_by(CaseTask.created_at)).all()
    timeline = db.scalars(
        select(CaseTimeline).where(CaseTimeline.case_id == case.id).order_by(CaseTimeline.event_date)
    ).all()

    return CaseSummary(
        case=case,
        facts=facts,
        documents=documents,
        drafts=drafts,
        tasks=tasks,
        timeline=timeline,
    )
