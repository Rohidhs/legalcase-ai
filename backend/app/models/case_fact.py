import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class CaseFact(Base):
    __tablename__ = "case_facts"
    __table_args__ = (UniqueConstraint("case_id", "fact_key", name="uq_fact_per_case"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("cases.id", ondelete="CASCADE"), nullable=False, index=True
    )

    fact_key: Mapped[str] = mapped_column(String(150), nullable=False)  # e.g. "salary_due", "joining_date"
    fact_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(String(30), nullable=False, default="ai_extracted")
    # "ai_extracted" | "user_provided"

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    case: Mapped["Case"] = relationship("Case", back_populates="facts")

    def __repr__(self) -> str:
        return f"<CaseFact case_id={self.case_id} {self.fact_key}={self.fact_value!r}>"
