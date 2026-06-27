from pydantic import BaseModel

from app.schemas.case import CaseRead
from app.schemas.document import DocumentRead
from app.schemas.draft import ComplaintDraftRead
from app.schemas.fact import CaseFactRead
from app.schemas.task import TaskRead
from app.schemas.timeline import TimelineEventRead


class CaseSummary(BaseModel):
    case: CaseRead
    facts: list[CaseFactRead]
    documents: list[DocumentRead]
    drafts: list[ComplaintDraftRead]
    tasks: list[TaskRead]
    timeline: list[TimelineEventRead]
