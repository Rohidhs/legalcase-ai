import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.case_timeline import CaseTimeline
from app.models.user import User
from app.schemas.timeline import TimelineEventCreate, TimelineEventRead
from app.services.case_service import get_owned_case_or_404

router = APIRouter(prefix="/cases/{case_id}/timeline", tags=["timeline"])


@router.get("", response_model=list[TimelineEventRead])
def list_timeline(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    stmt = select(CaseTimeline).where(CaseTimeline.case_id == case.id).order_by(CaseTimeline.event_date)
    return db.scalars(stmt).all()


@router.post("", response_model=TimelineEventRead, status_code=201)
def create_timeline_event(
    case_id: uuid.UUID,
    payload: TimelineEventCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    event = CaseTimeline(
        case_id=case.id,
        event_date=payload.event_date,
        description=payload.description,
        event_type="custom",
        created_by="user",
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=204)
def delete_timeline_event(
    case_id: uuid.UUID,
    event_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = get_owned_case_or_404(case_id, current_user, db)
    event = db.scalar(select(CaseTimeline).where(CaseTimeline.id == event_id, CaseTimeline.case_id == case.id))
    if event is not None:
        db.delete(event)
        db.commit()
    return None
