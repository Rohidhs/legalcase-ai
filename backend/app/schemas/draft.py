import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DraftGenerateRequest(BaseModel):
    draft_type: str = Field(pattern="^(complaint_letter|email|legal_notice|evidence_summary|chronology)$")


class DraftUpdateRequest(BaseModel):
    content: str = Field(min_length=1)


class ComplaintDraftRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    draft_type: str
    content: str
    version: int
    is_user_edited: bool
    created_at: datetime
    updated_at: datetime
