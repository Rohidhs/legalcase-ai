import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.case_fact import CaseFact
from app.models.user import User
from app.schemas.case import CaseRead
from app.schemas.fact import CaseFactRead
from app.schemas.intake import IntakeMessageRequest, IntakeMessageResponse
from app.services.ai.json_utils import LLMJsonParseError
from app.services.ai.orchestrator import CaseOrchestrator
from app.services.case_service import get_owned_case_or_404
from app.services.timeline_service import add_timeline_event
from app.utils.exceptions import UpstreamAIError

router = APIRouter(prefix="/cases/{case_id}", tags=["intake"])


@router.post("/intake/message", response_model=IntakeMessageResponse)
def send_intake_message(
    case_id: uuid.UUID,
    payload: IntakeMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    orchestrator = CaseOrchestrator(db)
    try:
        result = orchestrator.run_intake_turn(
            case=case,
            conversation_history=[turn.model_dump() for turn in payload.history],
            latest_message=payload.message,
        )
    except LLMJsonParseError:
        raise UpstreamAIError(
            detail="The assistant gave an unexpected response. Try rephrasing your last message."
        )
    return result


@router.get("/facts", response_model=list[CaseFactRead])
def list_case_facts(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    return db.scalars(select(CaseFact).where(CaseFact.case_id == case.id).order_by(CaseFact.created_at)).all()


@router.post("/classify", response_model=CaseRead)
def classify_case(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    orchestrator = CaseOrchestrator(db)
    try:
        updated_case = orchestrator.run_classification(case)
    except LLMJsonParseError:
        raise UpstreamAIError(detail="The classifier gave an unexpected response. Try again in a moment.")

    category_label = updated_case.category.name if updated_case.category else "Unknown"
    subcategory_label = updated_case.subcategory.name if updated_case.subcategory else ""
    add_timeline_event(
        db,
        case_id=case.id,
        description=f"Case classified as {category_label} · {subcategory_label}",
        event_type="classification",
        created_by="ai",
    )
    return updated_case
