import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CaseCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=10)
    category_id: int | None = None
    subcategory_id: int | None = None
    amount_involved: Decimal | None = None
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    incident_date: date | None = None
    urgency: str = Field(default="normal", pattern="^(low|normal|high)$")


class CaseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, min_length=10)
    category_id: int | None = None
    subcategory_id: int | None = None
    amount_involved: Decimal | None = None
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    incident_date: date | None = None
    urgency: str | None = Field(default=None, pattern="^(low|normal|high)$")
    status: str | None = Field(default=None, pattern="^(intake|classified|drafting|completed)$")


class CaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: str
    category_id: int | None
    subcategory_id: int | None
    classification_confidence: float | None
    classification_rationale: str | None
    amount_involved: Decimal | None
    city: str | None
    state: str | None
    incident_date: date | None
    urgency: str
    status: str
    created_at: datetime
    updated_at: datetime


class CaseListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    status: str
    urgency: str
    category_id: int | None
    subcategory_id: int | None
    created_at: datetime
    updated_at: datetime
