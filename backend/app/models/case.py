import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Case(Base):
    __tablename__ = "cases"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"), nullable=True)
    subcategory_id: Mapped[int | None] = mapped_column(ForeignKey("subcategories.id"), nullable=True)
    classification_confidence: Mapped[float | None] = mapped_column(nullable=True)
    classification_rationale: Mapped[str | None] = mapped_column(Text, nullable=True)

    amount_involved: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    incident_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    urgency: Mapped[str] = mapped_column(String(20), nullable=False, default="normal")  # low | normal | high
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="intake")
    # intake | classified | drafting | completed

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    owner: Mapped["User"] = relationship("User", back_populates="cases")
    category: Mapped["Category | None"] = relationship("Category")
    subcategory: Mapped["Subcategory | None"] = relationship("Subcategory")
    facts: Mapped[list["CaseFact"]] = relationship(
        "CaseFact", back_populates="case", cascade="all, delete-orphan"
    )
    documents: Mapped[list["Document"]] = relationship(
        "Document", back_populates="case", cascade="all, delete-orphan"
    )
    drafts: Mapped[list["ComplaintDraft"]] = relationship(
        "ComplaintDraft", back_populates="case", cascade="all, delete-orphan"
    )
    tasks: Mapped[list["CaseTask"]] = relationship(
        "CaseTask", back_populates="case", cascade="all, delete-orphan"
    )
    timeline_events: Mapped[list["CaseTimeline"]] = relationship(
        "CaseTimeline", back_populates="case", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Case id={self.id} title={self.title!r} status={self.status}>"
