import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Float, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class DocumentAnalysis(Base):
    __tablename__ = "document_analysis"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    extracted_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    document_category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    # e.g. "salary_slip", "rental_agreement", "bank_statement", "chat_screenshot", "id_proof", "other"
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    document: Mapped["Document"] = relationship("Document", back_populates="analysis")

    def __repr__(self) -> str:
        return f"<DocumentAnalysis document_id={self.document_id} category={self.document_category}>"
