import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentAnalysisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_category: str | None
    ai_summary: str | None
    confidence: float | None


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    file_name: str
    file_type: str
    file_size_bytes: int | None
    uploaded_at: datetime
    analysis: DocumentAnalysisRead | None = None


class ChecklistItem(BaseModel):
    key: str
    label: str


class EvidenceChecklistResponse(BaseModel):
    missing: list[ChecklistItem]
    covered: list[ChecklistItem]
