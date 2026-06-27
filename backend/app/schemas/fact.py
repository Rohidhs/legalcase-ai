import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CaseFactRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    fact_key: str
    fact_value: str | None
    source: str
    created_at: datetime
