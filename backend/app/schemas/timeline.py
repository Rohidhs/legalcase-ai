import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class TimelineEventCreate(BaseModel):
    event_date: date
    description: str = Field(min_length=1)


class TimelineEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    event_date: date
    event_type: str
    description: str
    created_by: str
    created_at: datetime
