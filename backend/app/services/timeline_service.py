import datetime as dt
import uuid

from sqlalchemy.orm import Session

from app.models.case_timeline import CaseTimeline


def add_timeline_event(
    db: Session,
    case_id: uuid.UUID,
    description: str,
    event_type: str = "custom",
    event_date: dt.date | None = None,
    created_by: str = "ai",
) -> CaseTimeline:
    event = CaseTimeline(
        case_id=case_id,
        event_date=event_date or dt.date.today(),
        event_type=event_type,
        description=description,
        created_by=created_by,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event
